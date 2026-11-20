"""MASTER / COORDINADOR: asigna particiones a los workers (planificación dinámica), supervisa,
reasigna si un worker falla y consolida con el Reducer."""
import queue
import socket
import threading
import time

from . import protocol
from .mapreduce import deserializar, reducer


class ConexionWorker:
    def __init__(self, host, port, token=None, timeout=600):
        self.host, self.port, self.token = host, port, token
        self.sock = socket.create_connection((host, port), timeout=30)
        self.sock.settimeout(timeout)
        self.vivo = True

    @property
    def nombre(self):
        return f"{self.host}:{self.port}"

    def pedir(self, **msg):
        if self.token:
            msg["token"] = self.token
        protocol.enviar(self.sock, msg)
        resp = protocol.recibir(self.sock)
        if not resp.get("ok"):
            raise RuntimeError(resp.get("error", "error en worker"))
        return resp

    def cerrar(self, apagar=False):
        try:
            if apagar:
                protocol.enviar(self.sock, {"cmd": "shutdown"})
                protocol.recibir(self.sock)
        except Exception:
            pass
        self.sock.close()


class Coordinador:
    def __init__(self, direcciones, token=None):
        """direcciones: lista de (host, puerto)."""
        self.conexiones = [ConexionWorker(h, p, token) for h, p in direcciones]
        self.info = []
        self.t_init = 0.0

    def iniciar(self, cargar=True):
        """Handshake + carga del CSV en cada worker (en paralelo). Devuelve info por worker.
        cargar=False: solo handshake (usado por el ML distribuido, que carga su propio dataset)."""
        t0 = time.perf_counter()
        for c in self.conexiones:
            c.hello = c.pedir(cmd="hello")
        if not cargar:
            self.t_init = time.perf_counter() - t0
            self.info = [{"worker": c.nombre, **c.hello} for c in self.conexiones]
            return self.info
        resultados = {}

        def cargar(c):
            resultados[c.nombre] = c.pedir(cmd="load")
        hilos = [threading.Thread(target=cargar, args=(c,)) for c in self.conexiones]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        self.t_init = time.perf_counter() - t0
        self.info = [{"worker": c.nombre, **c.hello, **resultados[c.nombre]} for c in self.conexiones]
        return self.info

    def ejecutar(self, n_particiones, operacion="completa"):
        t0 = time.perf_counter()
        cola = queue.Queue()
        for i in range(n_particiones):
            cola.put(i)
        parciales, log, lock = {}, [], threading.Lock()
        errores = []

        def bucle(c):
            while c.vivo:
                try:
                    i = cola.get_nowait()
                except queue.Empty:
                    return
                try:
                    r = c.pedir(cmd="map", particion=i, n_particiones=n_particiones, operacion=operacion)
                    with lock:
                        parciales[i] = deserializar(r["parcial"])
                        log.append({"particion": i, "worker": c.nombre, "host": r["hostname"],
                                    "pid_worker": r["pid"], "registros": r["registros"],
                                    "segundos": r["segundos"]})
                except Exception as e:  # tolerancia a fallos: reasigna la partición
                    c.vivo = False
                    cola.put(i)
                    errores.append(f"{c.nombre}: {e}")
                    return

        hilos = [threading.Thread(target=bucle, args=(c,)) for c in self.conexiones]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        if len(parciales) != n_particiones:
            raise RuntimeError(f"Faltan particiones ({len(parciales)}/{n_particiones}). {errores}")
        t_map = time.perf_counter() - t0
        t1 = time.perf_counter()
        resultado = reducer([parciales[i] for i in range(n_particiones)])
        t_reduce = time.perf_counter() - t1
        return resultado, {"t_map": t_map, "t_reduce": t_reduce, "t_proceso": t_map + t_reduce}, sorted(
            log, key=lambda x: x["particion"])

    # ---------- Utilidades genéricas (usadas por el ML distribuido) ----------
    def vivos(self):
        return [c for c in self.conexiones if c.vivo]

    def difundir(self, **msg):
        """BROADCAST: envía el mismo mensaje a todos los workers vivos en paralelo."""
        resp, errores = {}, []

        def enviar(c):
            try:
                resp[c.nombre] = c.pedir(**msg)
            except Exception as e:
                c.vivo = False
                errores.append(f"{c.nombre}: {e}")
        hilos = [threading.Thread(target=enviar, args=(c,)) for c in self.vivos()]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        if not resp:
            raise RuntimeError(f"Ningún worker respondió a {msg.get('cmd')}. {errores}")
        return resp

    def repartir(self, cmd, tareas, espera=0.05):
        """Planificación DINÁMICA de tareas independientes con TOLERANCIA A FALLOS.

        tareas: lista de dicts (argumentos del mensaje). Cada worker toma una tarea de la cola al
        quedar libre (balanceo de carga automático). Si un worker falla, su tarea vuelve a la cola y
        la toma otro worker vivo: los hilos siguen esperando mientras queden tareas sin resultado,
        de modo que una tarea reencolada nunca queda huérfana.
        Devuelve (respuestas en el orden de `tareas`, log por tarea, errores)."""
        cola = queue.Queue()
        for i, t in enumerate(tareas):
            cola.put(i)
        resultados, log, errores, lock = {}, [], [], threading.Lock()
        total = len(tareas)

        def bucle(c):
            while c.vivo:
                with lock:
                    if len(resultados) == total:
                        return
                try:
                    i = cola.get(timeout=espera)
                except queue.Empty:
                    continue
                t0 = time.perf_counter()
                try:
                    r = c.pedir(cmd=cmd, **tareas[i])
                except Exception as e:  # tolerancia a fallos: devolver la tarea a la cola
                    c.vivo = False
                    cola.put(i)
                    with lock:
                        errores.append(f"{c.nombre} falló en tarea {i}: {e}")
                    return
                with lock:
                    resultados[i] = r
                    log.append({"tarea": i, "worker": c.nombre, "host": r.get("hostname"),
                                "pid_worker": r.get("pid"),
                                "segundos_ida_vuelta": time.perf_counter() - t0})

        hilos = [threading.Thread(target=bucle, args=(c,)) for c in self.vivos()]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        if len(resultados) != total:
            raise RuntimeError(f"Faltan tareas ({len(resultados)}/{total}): no quedan workers vivos. {errores}")
        return [resultados[i] for i in range(total)], sorted(log, key=lambda x: x["tarea"]), errores

    def cerrar(self, apagar=True):
        for c in self.conexiones:
            c.cerrar(apagar)

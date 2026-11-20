"""Ejecución DISTRIBUIDA: Master + Workers por TCP.
- Modo local: lanza N workers como procesos independientes en localhost (puertos distintos).
  Son procesos con red propia entre sí, pero en la MISMA máquina: no son nodos físicos distintos.
- Modo remoto: usa --workers host:puerto ... apuntando a otras PCs/VM donde corriste worker.py."""
import socket
import subprocess
import sys
import time

from .config import ROOT, WORKER_BASE_PORT
from .coordinator import Coordinador


def _esperar_puerto(host, port, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            socket.create_connection((host, port), timeout=1).close()
            return
        except OSError:
            time.sleep(0.2)
    raise TimeoutError(f"El worker {host}:{port} no respondió")


def lanzar_workers_locales(n, csv, base_port=WORKER_BASE_PORT, token=None):
    procs = []
    for i in range(n):
        cmd = [sys.executable, "-m", "src.distributed.worker", "--host", "127.0.0.1",
               "--port", str(base_port + i)]
        if csv:
            cmd += ["--csv", str(csv)]
        if token:
            cmd += ["--token", token]
        procs.append(subprocess.Popen(cmd, cwd=str(ROOT)))
    for i in range(n):
        _esperar_puerto("127.0.0.1", base_port + i)
    return procs


def detener(procs):
    for p in procs:
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()


def parsear_workers(lista):
    out = []
    for w in lista:
        h, p = w.rsplit(":", 1)
        out.append((h, int(p)))
    return out


class MotorDistribuido:
    """Encapsula: lanzar workers (o conectarse a remotos), cargar datos, ejecutar y cerrar."""

    def __init__(self, csv, n_workers=None, remotos=None, token=None, base_port=WORKER_BASE_PORT):
        self.csv, self.n, self.remotos, self.token, self.base_port = csv, n_workers, remotos, token, base_port
        self.procs, self.coord, self.t_init = [], None, 0.0

    def iniciar(self, cargar=True):
        """cargar=False: solo handshake (el ML carga su propio dataset con ml_load)."""
        t0 = time.perf_counter()
        if self.remotos:
            dirs = parsear_workers(self.remotos)
        else:
            self.procs = lanzar_workers_locales(self.n, self.csv, self.base_port, self.token)
            dirs = [("127.0.0.1", self.base_port + i) for i in range(self.n)]
        self.coord = Coordinador(dirs, self.token)
        self.info = self.coord.iniciar(cargar)
        self.t_init = time.perf_counter() - t0
        self.n = len(dirs)
        return self.info

    def ejecutar(self, n_particiones, operacion="completa"):
        return self.coord.ejecutar(n_particiones, operacion)

    def cerrar(self):
        if self.coord:
            self.coord.cerrar(apagar=True)
        detener(self.procs)

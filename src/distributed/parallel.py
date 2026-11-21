"""Procesamiento PARALELO con multiprocessing (varios procesos en UNA sola máquina).
Esto demuestra paralelismo, NO distribución física entre nodos.
Se usa el contexto 'spawn' (el de Windows) para que el costo de serialización sea real."""
import multiprocessing as mp
import os
import time
from .mapreduce import map_particion, reducer


def _tarea(args):
    idx, particion, operacion = args
    inicio = time.time()  # reloj de pared: comparable entre procesos (diagrama de Gantt)
    t = time.perf_counter()
    parcial = map_particion(particion, operacion)
    return idx, os.getpid(), len(particion), time.perf_counter() - t, parcial, inicio


def _noop(_):
    return os.getpid()


class MotorParalelo:
    def __init__(self, n_procesos):
        self.n = n_procesos
        self.pool = None
        self.t_init = 0.0

    def iniciar(self):
        t0 = time.perf_counter()
        self.pool = mp.get_context("spawn").Pool(self.n)
        self.pool.map(_noop, range(self.n * 4))  # fuerza el arranque real de los procesos
        self.t_init = time.perf_counter() - t0

    def ejecutar(self, particiones, operacion="completa"):
        t0 = time.perf_counter()
        t0_pared = time.time()
        tareas = [(i, p, operacion) for i, p in enumerate(particiones)]
        salidas = list(self.pool.imap_unordered(_tarea, tareas, chunksize=1))
        t_map = time.perf_counter() - t0  # incluye serialización y transferencia de datos
        t1 = time.perf_counter()
        resultado = reducer([s[4] for s in salidas])
        t_reduce = time.perf_counter() - t1
        log = [{"particion": i, "worker": f"pid-{pid}", "registros": n, "inicio_s": ini - t0_pared, "segundos": seg}
               for i, pid, n, seg, _, ini in sorted(salidas, key=lambda s: s[0])]
        return resultado, {"t_map": t_map, "t_reduce": t_reduce, "t_proceso": t_map + t_reduce}, log

    def cerrar(self):
        if self.pool:
            self.pool.close()
            self.pool.join()
            self.pool = None

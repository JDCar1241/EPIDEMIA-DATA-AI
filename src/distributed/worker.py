"""WORKER: proceso independiente que escucha por TCP y ejecuta tareas MAP sobre su partición.

Uso (en cada nodo/PC que actúe como worker):
    python -m src.distributed.worker --host 0.0.0.0 --port 5001 --csv RUTA/dengue_limpio.csv

Modelo "mover el cómputo al dato": cada worker tiene su copia local del CSV, la carga una vez en
memoria y el Master solo envía mensajes pequeños ("procesa la partición i de n"). Nunca se transmiten
los registros por la red.
"""
import argparse
import os
import socket
import time
import traceback

from . import protocol
from .config import ML_CSV, resolver_csv
from .data_io import leer_registros
from .mapreduce import map_particion, serializar
from .partitioning import limites


class Worker:
    def __init__(self, csv, token=None):
        self.csv = csv
        self.token = token
        self.registros = None
        self.ml = None        # DatosML cargado con ml_load
        self.booster = None   # modelo recibido con ml_set_model
        self.hostname = socket.gethostname()

    def cargar(self):
        if self.registros is None:
            self.registros, seg = leer_registros(self.csv)
            self.seg_carga = seg
        return {"filas": len(self.registros), "bytes_csv": os.path.getsize(self.csv),
                "segundos_carga": round(getattr(self, "seg_carga", 0.0), 4)}

    def manejar(self, msg):
        if self.token and msg.get("token") != self.token:
            return {"ok": False, "error": "token inválido"}
        cmd = msg.get("cmd")
        base = {"hostname": self.hostname, "pid": os.getpid()}
        if cmd == "hello":
            return {"ok": True, "cpus": os.cpu_count(), **base}
        if cmd == "load":
            return {"ok": True, **self.cargar(), **base}
        if cmd == "map":
            if self.registros is None:
                self.cargar()
            i, n = msg["particion"], msg["n_particiones"]
            a, b = limites(len(self.registros), n, i)
            t = time.perf_counter()
            parcial = map_particion(self.registros[a:b], msg["operacion"])
            return {"ok": True, "particion": i, "registros": b - a,
                    "segundos": time.perf_counter() - t, "parcial": serializar(parcial), **base}
        if cmd.startswith("ml_"):
            return {"ok": True, **self.manejar_ml(cmd, msg), **base}
        return {"ok": False, "error": f"comando desconocido: {cmd}"}

    # ---------- Machine Learning distribuido (ver ml_distribuido.py) ----------
    def manejar_ml(self, cmd, msg):
        from . import ml_distribuido as ml
        if cmd == "ml_load":
            csv = msg.get("csv") or str(ML_CSV)
            if self.ml is None or self.ml.csv != csv:
                self.ml = ml.DatosML(csv)
            return self.ml.resumen()
        if self.ml is None:
            raise RuntimeError("Primero envíe ml_load")
        n_jobs = msg.get("n_jobs", 1)
        if cmd == "ml_train":
            return {"resultado": ml.entrenar_config(self.ml, msg["config"], n_jobs)}
        if cmd == "ml_final":
            texto, seg = ml.entrenar_final(self.ml, msg["config"], msg["n_iter"], n_jobs)
            return {"modelo": texto, "segundos": seg}
        if cmd == "ml_set_model":
            self.booster = ml.cargar_modelo(msg["modelo"])
            return {"bytes_modelo": len(msg["modelo"])}
        if cmd == "ml_predict":
            if self.booster is None:
                raise RuntimeError("Primero envíe ml_set_model")
            return {"resultado": ml.predecir_bloque(self.ml, self.booster, msg["bloque"],
                                                    msg["n_bloques"], n_jobs)}
        raise ValueError(f"comando ML desconocido: {cmd}")

    def servir(self, host, port):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(5)
        print(f"[worker {self.hostname}:{port} pid={os.getpid()}] listo. CSV={self.csv}", flush=True)
        salir = False
        while not salir:
            conn, addr = srv.accept()
            with conn:
                while True:
                    try:
                        msg = protocol.recibir(conn)
                    except (ConnectionError, OSError):
                        break
                    if msg.get("cmd") == "shutdown":
                        protocol.enviar(conn, {"ok": True})
                        salir = True
                        break
                    try:
                        resp = self.manejar(msg)
                    except Exception:
                        resp = {"ok": False, "error": traceback.format_exc()}
                    protocol.enviar(conn, resp)
        srv.close()
        print("[worker] apagado", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Worker de EPIDEMIA DATA AI")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5001)
    ap.add_argument("--csv", default=None)
    ap.add_argument("--token", default=None)
    a = ap.parse_args()
    try:
        csv = resolver_csv(a.csv)
    except FileNotFoundError:
        csv = None  # sin el CSV de dengue el worker solo atiende tareas de ML (ml_*)
    Worker(csv, a.token).servir(a.host, a.port)


if __name__ == "__main__":
    main()

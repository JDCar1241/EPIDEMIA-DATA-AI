"""Procesamiento SECUENCIAL: un solo proceso recorre todas las particiones."""
import time
from .mapreduce import map_particion, reducer


def ejecutar_secuencial(particiones, operacion="completa"):
    t0 = time.perf_counter()
    parciales, log = [], []
    for i, part in enumerate(particiones):
        t = time.perf_counter()
        parciales.append(map_particion(part, operacion))
        log.append({"particion": i, "worker": "proceso-principal", "registros": len(part),
                    "inicio_s": t - t0, "segundos": time.perf_counter() - t})
    t_map = time.perf_counter() - t0
    t1 = time.perf_counter()
    resultado = reducer(parciales)
    t_reduce = time.perf_counter() - t1
    return resultado, {"t_map": t_map, "t_reduce": t_reduce, "t_proceso": t_map + t_reduce}, log


def baseline_pandas(df, operacion="completa"):
    """Implementación INDEPENDIENTE (groupby vectorizado) usada solo para validar el MapReduce.
    No se usa para calcular speedup (es otra implementación distinta)."""
    from .mapreduce import OPERACIONES
    d = df.assign(c=(df["tipo_dx"] == "C").astype(int), p=(df["tipo_dx"] == "P").astype(int))
    cols = {"anio_departamento": ["ano", "departamento"], "departamento": ["departamento"],
            "anio": ["ano"], "semana": ["semana"], "diagnostico": ["diagnostic"], "ubigeo": ["ubigeo"]}
    res = {}
    for fam in OPERACIONES[operacion]:
        g = d.groupby(cols[fam]).agg(t=("c", "size"), c=("c", "sum"), p=("p", "sum"))
        for k, row in g.iterrows():
            k = k if isinstance(k, tuple) else (k,)
            clave = (fam, *[x.item() if hasattr(x, "item") else x for x in k])
            res[clave] = [int(row.t), int(row.c), int(row.p)]
    return res

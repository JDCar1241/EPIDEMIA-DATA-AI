"""Ejecuciones en vivo del cómputo distribuido lanzadas desde el dashboard.

Se ejecuta un trabajo a la vez (los workers usan puertos fijos) en un hilo de fondo; el frontend
consulta su estado. Los workers usan puertos desde 5401 para no chocar con las ejecuciones por consola
(5001) ni con las pruebas (5301/5311). No se escriben archivos: el resultado se devuelve como JSON.
"""
import os
import threading
import time
import traceback
import uuid

PUERTO_API = 5401
# Límite de workers por ejecución. En un servidor pequeño (p. ej. Render gratuito, 512 MB) se fija
# EPIDEMIA_MAX_WORKERS=1 para permitir solo ejecuciones secuenciales y evitar quedarse sin memoria.
MAX_WORKERS = max(1, int(os.environ.get("EPIDEMIA_MAX_WORKERS", "8")))


def config():
    """Qué puede ejecutarse en vivo en este servidor (lo consulta el dashboard)."""
    from src.distributed.config import resolver_csv
    try:
        resolver_csv(None)
        csv_ok = True
    except FileNotFoundError:
        csv_ok = False
    return {"max_workers": MAX_WORKERS, "distribuido_disponible": MAX_WORKERS >= 2,
            "mapreduce_disponible": csv_ok}
_lock = threading.Lock()
_trabajos = {}
_activo = {"id": None}


def _ejecutar_mapreduce(modo, workers, particiones=16):
    from src.distributed import validate
    from src.distributed.config import resolver_csv, resolver_referencia
    from src.distributed.data_io import leer_registros
    from src.distributed.mapreduce import OPERACIONES, a_tablas
    from src.distributed.partitioning import particionar

    try:
        csv = resolver_csv(None)
    except FileNotFoundError:
        raise RuntimeError("El MapReduce necesita el CSV del dataset (data/processed/dengue_limpio.csv), "
                           "que no se sube a GitHub. Genérelo con src/data_processing/generar_dataset_limpio.py.")
    t0 = time.perf_counter()
    registros, t_lec = leer_registros(csv)
    info, errores, t_init = [], [], 0.0
    if modo == "secuencial":
        from src.distributed.sequential import ejecutar_secuencial
        res, tm, log = ejecutar_secuencial(particionar(registros, particiones), "completa")
    elif modo == "paralelo":
        from src.distributed.parallel import MotorParalelo
        m = MotorParalelo(workers)
        m.iniciar()
        t_init = m.t_init
        try:
            res, tm, log = m.ejecutar(particionar(registros, particiones), "completa")
        finally:
            m.cerrar()
    else:
        from src.distributed.distributed import MotorDistribuido
        m = MotorDistribuido(csv, n_workers=workers, base_port=PUERTO_API)
        try:
            info = m.iniciar()
            t_init = m.t_init
            res, tm, log = m.ejecutar(particiones, "completa")
            errores = list(m.coord.errores)
        finally:
            m.cerrar()
    problemas = (validate.validar_totales(res, OPERACIONES["completa"])
                 + validate.validar_log(log, len(registros), particiones))
    ref = resolver_referencia()
    dif_ref = None
    if ref:
        _, dif = validate.comparar_con_referencia(res, ref)
        dif_ref = len(dif)
    deps = a_tablas(res)["departamento"].sort_values("total_notificaciones", ascending=False).head(10)
    return {
        "tipo": "mapreduce", "modo": modo, "workers": workers if modo != "secuencial" else 1,
        "registros": len(registros), "particiones": particiones,
        "totales": validate.totales(res),
        "validacion_ok": not problemas, "problemas": problemas, "diferencias_referencia": dif_ref,
        "tiempos": {"t_lectura": t_lec, "t_init": t_init, "t_map": tm["t_map"], "t_reduce": tm["t_reduce"],
                    "t_proceso": tm["t_proceso"], "t_total": time.perf_counter() - t0},
        "tareas": log, "info_workers": info, "fallos_tolerados": errores,
        "top_departamentos": deps.to_dict(orient="records"),
    }


def _ejecutar_ml(modo, workers, busqueda):
    from src.distributed import ml_job
    if modo == "secuencial":
        r = ml_job.correr_secuencial(busqueda=busqueda, n_bloques=8)
    else:
        r = ml_job.correr_distribuido(busqueda=busqueda, n_bloques=8, n_workers=workers, base_port=PUERTO_API)
    prob, misma = ml_job.validar(r, busqueda)
    m = r["mejor"]
    return {
        "tipo": "ml", "modo": modo, "workers": r["n_workers"], "busqueda": busqueda,
        "configuraciones": len(r["busqueda"]),
        "mejor": {k: m[k] for k in ("nombre", "num_leaves", "learning_rate", "min_child_samples",
                                     "reg_lambda", "mejor_iteracion", "MAE")},
        "metricas_prueba_2025": r["metricas_prueba_2025"],
        "validacion_notebook": "OK" if (misma and not prob) else ("no aplica" if not misma and busqueda != "notebook"
                                                                  else prob),
        "tiempos": r["tiempos"], "tareas": r["log"], "fallos_tolerados": r.get("fallos", []),
        "info_workers": r.get("workers", []), "bytes_modelo": r.get("bytes_modelo"),
    }


def _correr(tid, fn, kwargs):
    t = _trabajos[tid]
    t.update(estado="ejecutando", inicio=time.time())
    try:
        t["resultado"] = fn(**kwargs)
        t["estado"] = "completado"
    except Exception as e:  # el error se muestra en el dashboard
        t.update(estado="error", error=str(e), detalle=traceback.format_exc(limit=3))
    finally:
        t["fin"] = time.time()
        with _lock:
            _activo["id"] = None


def lanzar(tipo, modo, workers=4, busqueda="notebook"):
    if tipo not in ("mapreduce", "ml"):
        raise ValueError("tipo debe ser 'mapreduce' o 'ml'")
    validos = ("secuencial", "paralelo", "distribuido") if tipo == "mapreduce" else ("secuencial", "distribuido")
    if modo not in validos:
        raise ValueError(f"modo inválido para {tipo}: {modo}")
    if modo != "secuencial" and MAX_WORKERS < 2:
        raise ValueError("Este servidor solo permite ejecuciones secuenciales (memoria limitada). "
                         "La ejecución paralela y distribuida se demuestra en la instalación local.")
    if modo != "secuencial" and not 2 <= workers <= MAX_WORKERS:
        raise ValueError(f"workers debe estar entre 2 y {MAX_WORKERS} en este servidor")
    with _lock:
        if _activo["id"]:
            raise RuntimeError("Ya hay una ejecución en curso; espere a que termine.")
        tid = uuid.uuid4().hex[:8]
        _activo["id"] = tid
        _trabajos[tid] = {"id": tid, "tipo": tipo, "modo": modo, "workers": workers, "busqueda": busqueda,
                          "estado": "pendiente", "creado": time.time()}
    fn, kw = ((_ejecutar_mapreduce, {"modo": modo, "workers": workers}) if tipo == "mapreduce"
              else (_ejecutar_ml, {"modo": modo, "workers": workers, "busqueda": busqueda}))
    threading.Thread(target=_correr, args=(tid, fn, kw), daemon=True).start()
    return _trabajos[tid]


def estado(tid):
    if tid not in _trabajos:
        raise KeyError(tid)
    t = dict(_trabajos[tid])
    if t["estado"] == "ejecutando":
        t["transcurrido"] = time.time() - t["inicio"]
    return t

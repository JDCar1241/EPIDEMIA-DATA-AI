"""Orquestación del ML distribuido: mismo flujo en modo SECUENCIAL (un proceso) y DISTRIBUIDO
(Master + Workers TCP). Las fases y los tiempos se miden por separado para el benchmark.

  Fase 1  búsqueda de hiperparámetros   -> paralelismo de TAREAS (una configuración por tarea)
  Fase 2  entrenamiento del modelo final -> una tarea (la ejecuta un worker)
  Fase 3  difusión del modelo            -> BROADCAST del modelo (texto LightGBM) a los workers
  Fase 4  predicción 2025                -> paralelismo de DATOS (un bloque de distritos por tarea)
"""
import time

import pandas as pd

from . import ml_distribuido as ml
from .config import ML_CSV, RESULTS


def _configs(busqueda):
    return [{**c, "orden": k} for k, c in enumerate(ml.obtener_configs(busqueda))]


def _salida(modo, datos, busqueda_res, mejor, tabla, met, tiempos, log=None, extra=None):
    return {"modo": modo, "tipo_busqueda": (extra or {}).pop("tipo_busqueda", None), "datos": datos.resumen() if datos is not None else None,
            "busqueda": busqueda_res, "mejor": mejor, "predicciones": tabla,
            "metricas_prueba_2025": met, "tiempos": tiempos, "log": log or [], **(extra or {})}


def correr_secuencial(csv=None, busqueda="notebook", n_bloques=4, n_jobs=1):
    t0 = time.perf_counter()
    datos = ml.DatosML(csv or ML_CSV)
    t_init = time.perf_counter() - t0

    t = time.perf_counter()
    res = [ml.entrenar_config(datos, c, n_jobs) for c in _configs(busqueda)]
    t_busq = time.perf_counter() - t
    mejor = ml.elegir_mejor(res)

    t = time.perf_counter()
    texto, _ = ml.entrenar_final(datos, mejor, mejor["mejor_iteracion"], n_jobs)
    booster = ml.cargar_modelo(texto)
    t_final = time.perf_counter() - t

    t = time.perf_counter()
    bloques = [ml.predecir_bloque(datos, booster, i, n_bloques, n_jobs) for i in range(n_bloques)]
    tabla, met = ml.consolidar_predicciones(datos, bloques)
    t_pred = time.perf_counter() - t

    tiempos = {"t_init": t_init, "t_busqueda": t_busq, "t_final": t_final, "t_difusion": 0.0,
               "t_prediccion": t_pred}
    tiempos["t_proceso"] = t_busq + t_final + t_pred
    tiempos["t_total"] = time.perf_counter() - t0
    log = [{"fase": "busqueda", "tarea": r["orden"], "worker": "local", "segundos": r["segundos"]} for r in res]
    return _salida("secuencial", datos, res, mejor, tabla, met, tiempos, log,
                   {"bytes_modelo": len(texto), "n_workers": 1, "tipo_busqueda": busqueda})


def correr_distribuido(csv=None, busqueda="notebook", n_bloques=4, n_jobs=1, n_workers=4,
                       remotos=None, token=None, base_port=None):
    from .config import resolver_csv
    from .distributed import MotorDistribuido
    try:
        dengue_csv = resolver_csv(None)
    except FileNotFoundError:
        dengue_csv = None
    t0 = time.perf_counter()
    extra = {"base_port": base_port} if base_port else {}
    motor = MotorDistribuido(dengue_csv, n_workers=n_workers, remotos=remotos, token=token, **extra)
    try:
        info = motor.iniciar(cargar=False)
        coord = motor.coord
        # Cada worker carga SU copia local del dataset ML ("mover el cómputo al dato").
        # Con workers remotos no se envía ruta: cada uno usa su propio data/reports/.
        carga = coord.difundir(cmd="ml_load", csv=None if remotos else str(csv or ML_CSV))
        t_init = time.perf_counter() - t0

        # Fase 1: búsqueda distribuida
        t = time.perf_counter()
        configs = _configs(busqueda)
        resp, log_b, err_b = coord.repartir("ml_train", [{"config": c, "n_jobs": n_jobs} for c in configs])
        res = [r["resultado"] for r in resp]
        t_busq = time.perf_counter() - t
        mejor = ml.elegir_mejor(res)

        # Fase 2: modelo final (una tarea, la toma el primer worker libre)
        t = time.perf_counter()
        (fin,), log_f, err_f = coord.repartir("ml_final", [{"config": mejor, "n_iter": mejor["mejor_iteracion"],
                                                           "n_jobs": n_jobs}])
        texto = fin["modelo"]
        t_final = time.perf_counter() - t

        # Fase 3: difusión del modelo a todos los workers vivos
        t = time.perf_counter()
        coord.difundir(cmd="ml_set_model", modelo=texto)
        t_dif = time.perf_counter() - t

        # Fase 4: predicción distribuida por bloques de distritos + consolidación (reduce)
        t = time.perf_counter()
        resp, log_p, err_p = coord.repartir("ml_predict", [{"bloque": i, "n_bloques": n_bloques, "n_jobs": n_jobs}
                                                           for i in range(n_bloques)])
        bloques = [r["resultado"] for r in resp]
        datos_local = ml.DatosML(csv or ML_CSV)  # el coordinador solo necesita los identificadores y y_test
        tabla, met = ml.consolidar_predicciones(datos_local, bloques)
        t_pred = time.perf_counter() - t
    finally:
        motor.cerrar()

    tiempos = {"t_init": t_init, "t_busqueda": t_busq, "t_final": t_final, "t_difusion": t_dif,
               "t_prediccion": t_pred}
    tiempos["t_proceso"] = t_busq + t_final + t_dif + t_pred
    tiempos["t_total"] = time.perf_counter() - t0
    log = ([{"fase": "busqueda", **l, "segundos": res[l["tarea"]]["segundos"]} for l in log_b]
           + [{"fase": "modelo_final", **l, "segundos": fin["segundos"]} for l in log_f]
           + [{"fase": "prediccion", **l, "segundos": bloques[l["tarea"]]["segundos"],
               "distritos": bloques[l["tarea"]]["distritos"]} for l in log_p])
    return _salida("distribuido", datos_local, res, mejor, tabla, met, tiempos, log,
                   {"workers": info, "carga_workers": carga, "bytes_modelo": len(texto),
                    "n_workers": len(info), "fallos": err_b + err_f + err_p, "tipo_busqueda": busqueda})


def validar(r, busqueda):
    """Comprueba que el resultado reproduce el notebook 06 (si se eligió la misma configuración)."""
    ref, mejor, prob = ml.REFERENCIA_NOTEBOOK, r["mejor"], []
    misma = all(mejor[k] == ref[k] for k in ml.CLAVES_CONFIG) and mejor["mejor_iteracion"] == ref["mejor_iteracion"]
    if busqueda == "notebook" and not misma:
        prob.append(f"la mejor configuración difiere del notebook: {mejor}")
    if misma:
        if round(mejor["MAE"], 4) != ref["MAE_validacion_2024"]:
            prob.append(f"MAE validación {mejor['MAE']:.4f} != {ref['MAE_validacion_2024']}")
        if round(r["metricas_prueba_2025"]["MAE"], 4) != ref["MAE_prueba_2025"]:
            prob.append(f"MAE prueba {r['metricas_prueba_2025']['MAE']:.4f} != {ref['MAE_prueba_2025']}")
        nb = ML_CSV.parent / "predicciones_dengue_2025.csv"
        if nb.exists():
            p_nb = pd.read_csv(nb)["casos_predichos_lightgbm"].to_numpy()
            dif = abs(p_nb - r["predicciones"]["casos_predichos_lightgbm"].to_numpy()).max()
            if dif > 0.006:  # el CSV del notebook está redondeado a 2 decimales
                prob.append(f"predicciones difieren del notebook (máx {dif:.4f})")
    return prob, misma


def guardar(r, carpeta=None):
    import json
    nombre = r["modo"] if r["modo"] == "secuencial" else f"distribuido_{r['n_workers']}"
    out = carpeta or (RESULTS / "ml_distribuido" / f"busqueda_{r['tipo_busqueda']}" / nombre)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(r["busqueda"]).sort_values("MAE").to_csv(out / "busqueda_hiperparametros.csv",
                                                           index=False, encoding="utf-8")
    r["predicciones"].to_csv(out / "predicciones_2025.csv", index=False, encoding="utf-8")
    pd.DataFrame(r["log"]).to_csv(out / "tareas_por_worker.csv", index=False, encoding="utf-8")
    resumen = {k: v for k, v in r.items() if k not in ("busqueda", "predicciones", "log")}
    (out / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False, default=str),
                                      encoding="utf-8")
    return out

"""Benchmark: misma operación, mismo dataset, tres modos de ejecución, varias repeticiones.

Qué mide cada columna (se documenta también en el informe):
  t_lectura   : leer el CSV a memoria (una vez, común a todos los modos; no entra en speedup)
  t_particion : dividir en bloques (común a todos)
  t_init      : arranque de procesos/workers (+ carga del CSV en cada worker en el modo distribuido)
  t_proceso   : MAP + transferencia + REDUCE (mediana de las repeticiones)  <-- base del speedup
  t_total     : t_init + t_proceso (costo de un solo uso, sin lectura inicial del master)
"""
import json
import os
import statistics as st
import time

import pandas as pd

from . import validate
from .config import ESPERADO, N_PARTICIONES, RESULTS, resolver_csv, resolver_referencia
from .data_io import leer_registros
from .distributed import MotorDistribuido
from .mapreduce import OPERACIONES, a_tablas
from .memoria import MonitorMemoria
from .parallel import MotorParalelo
from .partitioning import particionar
from .sequential import ejecutar_secuencial


def _medir(fn, repeticiones):
    tiempos, ultimo = [], None
    for _ in range(repeticiones):
        res, tm, log = fn()
        tiempos.append(tm["t_proceso"])
        ultimo = (res, tm, log)
    return tiempos, ultimo


def correr(csv=None, operacion="completa", n_particiones=N_PARTICIONES, repeticiones=5,
           paralelo=(2, 4), distribuido=(2, 4), remotos=None, token=None, out=None):
    out = out or (RESULTS / "benchmarks")
    out.mkdir(parents=True, exist_ok=True)
    csv = resolver_csv(csv)
    familias = OPERACIONES[operacion]
    print(f"CSV: {csv} ({os.path.getsize(csv)/1e6:.1f} MB) | operación={operacion} | "
          f"particiones={n_particiones} | repeticiones={repeticiones} | CPUs={os.cpu_count()}")

    registros, t_lectura = leer_registros(csv)
    n = len(registros)
    t0 = time.perf_counter()
    particiones = particionar(registros, n_particiones)
    t_part = time.perf_counter() - t0
    print(f"Registros leídos: {n:,} en {t_lectura:.2f}s | particionado: {t_part:.3f}s")

    filas, detalle, resultados = [], {}, {}

    def fila(tipo, workers, tiempos, t_init, mem, log):
        return {
            "tipo_procesamiento": tipo, "numero_trabajadores": workers,
            "numero_particiones": n_particiones, "cantidad_registros": n,
            "repeticiones": len(tiempos), "t_lectura_s": round(t_lectura, 4),
            "t_particion_s": round(t_part, 4), "t_init_s": round(t_init, 4),
            "t_proceso_mediana_s": round(st.median(tiempos), 4),
            "t_proceso_media_s": round(st.mean(tiempos), 4),
            "t_proceso_desv_s": round(st.pstdev(tiempos), 4),
            "t_proceso_min_s": round(min(tiempos), 4), "t_proceso_max_s": round(max(tiempos), 4),
            "t_total_s": round(t_init + st.median(tiempos), 4),
            "memoria_pico_mb": round(mem, 1),
        }

    # --- SECUENCIAL ---
    with MonitorMemoria() as m:
        tiempos, (res, tm, log) = _medir(lambda: ejecutar_secuencial(particiones, operacion), repeticiones)
    filas.append(fila("secuencial", 1, tiempos, 0.0, m.pico, log))
    resultados["secuencial"] = res
    detalle["secuencial"] = {"tiempos_s": tiempos, "log": log}
    print(f"secuencial        : mediana {st.median(tiempos):.3f}s  {['%.2f' % t for t in tiempos]}")
    ref_seq = res

    # --- PARALELO ---
    for k in paralelo:
        motor = MotorParalelo(k)
        with MonitorMemoria() as m:
            motor.iniciar()
            tiempos, (res, tm, log) = _medir(lambda: motor.ejecutar(particiones, operacion), repeticiones)
        motor.cerrar()
        etiqueta = f"paralelo_{k}"
        filas.append(fila("paralelo", k, tiempos, motor.t_init, m.pico, log))
        resultados[etiqueta] = res
        detalle[etiqueta] = {"tiempos_s": tiempos, "t_init_s": motor.t_init, "log": log}
        print(f"paralelo ({k} proc): mediana {st.median(tiempos):.3f}s  init {motor.t_init:.2f}s")

    # --- DISTRIBUIDO ---
    configs = [("remoto", len(remotos))] if remotos else [("local", k) for k in distribuido]
    for modo, k in configs:
        motor = MotorDistribuido(csv, n_workers=k, remotos=remotos, token=token)
        with MonitorMemoria() as m:
            info = motor.iniciar()
            tiempos, (res, tm, log) = _medir(lambda: motor.ejecutar(n_particiones, operacion), repeticiones)
        motor.cerrar()
        etiqueta = f"distribuido_{k}"
        f = fila("distribuido", k, tiempos, motor.t_init, m.pico, log)
        f["modo_workers"] = modo
        filas.append(f)
        resultados[etiqueta] = res
        detalle[etiqueta] = {"tiempos_s": tiempos, "t_init_s": motor.t_init, "workers": info, "log": log}
        print(f"distribuido ({k} workers, {modo}): mediana {st.median(tiempos):.3f}s init {motor.t_init:.2f}s")

    # --- VALIDACIÓN DE EQUIVALENCIA ---
    ruta_ref = resolver_referencia()
    informe_val = {}
    for etiqueta, res in resultados.items():
        prob = validate.validar_totales(res, familias) if n == ESPERADO["total_notificaciones"] else []
        dif = validate.comparar_resultados(ref_seq, res)
        prob += validate.validar_log(detalle[etiqueta]["log"], n, n_particiones)
        informe_val[etiqueta] = {"identico_a_secuencial": not dif, "problemas": prob,
                                 "diferencias": len(dif)}
    ref_info = None
    if ruta_ref and "anio_departamento" in familias:
        nref, difs = validate.comparar_con_referencia(ref_seq, ruta_ref)
        ref_info = {"archivo": str(ruta_ref), "filas_referencia": nref, "diferencias": len(difs)}
    for f in filas:
        k = f"{f['tipo_procesamiento']}_{f['numero_trabajadores']}" if f["tipo_procesamiento"] != "secuencial" else "secuencial"
        v = informe_val[k]
        f["resultado_valido"] = bool(v["identico_a_secuencial"] and not v["problemas"])

    # --- Speedup / eficiencia ---
    df = pd.DataFrame(filas)
    base_p = df.loc[df.tipo_procesamiento == "secuencial", "t_proceso_mediana_s"].iloc[0]
    base_t = df.loc[df.tipo_procesamiento == "secuencial", "t_total_s"].iloc[0]
    df["speedup_proceso"] = (base_p / df["t_proceso_mediana_s"]).round(3)
    df["eficiencia_proceso"] = (df["speedup_proceso"] / df["numero_trabajadores"]).round(3)
    df["speedup_total"] = (base_t / df["t_total_s"]).round(3)
    df["eficiencia_total"] = (df["speedup_total"] / df["numero_trabajadores"]).round(3)
    df["mejora_pct_proceso"] = ((base_p - df["t_proceso_mediana_s"]) / base_p * 100).round(1)
    df.insert(0, "operacion", operacion)
    df["cpus_maquina"] = os.cpu_count()

    df.to_csv(out / "comparacion_rendimiento.csv", index=False, encoding="utf-8")
    json_dash = [{
        "tipo_procesamiento": r.tipo_procesamiento, "cantidad_registros": int(r.cantidad_registros),
        "numero_trabajadores": int(r.numero_trabajadores), "numero_particiones": int(r.numero_particiones),
        "tiempo_segundos": float(r.t_proceso_mediana_s), "speedup": float(r.speedup_proceso),
        "eficiencia": float(r.eficiencia_proceso)} for r in df.itertuples()]
    (out / "comparacion_rendimiento.json").write_text(json.dumps(json_dash, indent=2, ensure_ascii=False),
                                                      encoding="utf-8")
    (out / "detalle_benchmark.json").write_text(json.dumps(
        {"validacion": informe_val, "referencia_integrante3": ref_info, "detalle": detalle,
         "cpus": os.cpu_count(), "csv": str(csv), "bytes_csv": os.path.getsize(csv)},
        indent=1, ensure_ascii=False, default=str), encoding="utf-8")

    # --- Resultados MapReduce para el dashboard (provienen del modo secuencial, ya validados) ---
    dir_mr = RESULTS / "mapreduce"
    dir_mr.mkdir(parents=True, exist_ok=True)
    for fam, tabla in a_tablas(ref_seq).items():
        tabla.to_csv(dir_mr / f"resultados_mapreduce_{fam}.csv", index=False, encoding="utf-8")

    graficar(df, out)
    print("\n", df[["tipo_procesamiento", "numero_trabajadores", "t_proceso_mediana_s", "t_total_s",
                    "speedup_proceso", "eficiencia_proceso", "memoria_pico_mb", "resultado_valido"]].to_string(index=False))
    return df, informe_val


def graficar(df, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    etq = [f"{r.tipo_procesamiento}\n({r.numero_trabajadores})" for r in df.itertuples()]
    col = {"secuencial": "#6B6B6B", "paralelo": "#2F6F9F", "distribuido": "#C9792B"}
    colores = [col[t] for t in df.tipo_procesamiento]
    for nombre, y, titulo, yl in [
        ("grafico_tiempos.png", "t_proceso_mediana_s", "Tiempo de procesamiento (mediana)", "Segundos"),
        ("grafico_speedup.png", "speedup_proceso", "Speedup respecto al secuencial", "S = T_sec / T"),
        ("grafico_eficiencia.png", "eficiencia_proceso", "Eficiencia", "E = S / trabajadores"),
        ("grafico_memoria.png", "memoria_pico_mb", "Memoria pico (proceso + hijos)", "MB"),
    ]:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        b = ax.bar(etq, df[y], color=colores)
        ax.bar_label(b, fmt="%.2f" if y != "memoria_pico_mb" else "%.0f", fontsize=9)
        if y == "speedup_proceso":
            ax.axhline(1, color="k", ls="--", lw=1)
        ax.set_title(titulo)
        ax.set_ylabel(yl)
        fig.tight_layout()
        fig.savefig(out / nombre, dpi=140)
        plt.close(fig)
    # Tiempos con desglose
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(etq, df["t_init_s"], label="Inicialización", color="#B5B5B5")
    ax.bar(etq, df["t_proceso_mediana_s"], bottom=df["t_init_s"], label="Procesamiento", color=colores)
    ax.set_title("Tiempo total de un solo uso (inicialización + procesamiento)")
    ax.set_ylabel("Segundos")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "grafico_tiempo_total.png", dpi=140)
    plt.close(fig)

"""Benchmark del ML distribuido: secuencial vs distribuido (2 y 4 workers) para cada tipo de búsqueda.

  python -m src.distributed.main ml-benchmark [--repeticiones 3]

Genera en results/ml_distribuido/:
  comparacion_rendimiento_ml.csv   tiempos (mediana de las repeticiones), speedup y eficiencia
  grafico_tiempos_ml.png           inicialización vs cómputo por configuración (búsqueda ampliada)
y guarda la última corrida de cada modo en busqueda_<tipo>/<modo>/.
"""
import statistics

import pandas as pd

from . import ml_job
from .config import RESULTS

AZUL, NARANJA = "#2a78d6", "#eb6834"          # paleta categórica validada (slots 1 y 2)
SUPERFICIE, TEXTO, TEXTO_2, GRILLA = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"


def correr(busquedas=("notebook", "ampliada"), workers=(2, 4), repeticiones=3, bloques=8, n_jobs=1):
    filas = []
    for busq in busquedas:
        modos = [("secuencial", 1)] + [("distribuido", w) for w in workers]
        for modo, w in modos:
            corridas = []
            for _ in range(repeticiones):
                r = (ml_job.correr_secuencial(None, busq, bloques, n_jobs) if modo == "secuencial"
                     else ml_job.correr_distribuido(None, busq, bloques, n_jobs, w))
                corridas.append(r)
                print(f"  {busq:9s} {modo:11s} w={w} total={r['tiempos']['t_total']:.2f}s", flush=True)
            ml_job.guardar(corridas[-1])
            med = {k: statistics.median(c["tiempos"][k] for c in corridas) for k in corridas[0]["tiempos"]}
            m = corridas[-1]
            filas.append({"busqueda": busq, "modo": modo, "workers": w, "configuraciones": len(m["busqueda"]),
                          **{k: round(v, 4) for k, v in med.items()},
                          "mejor_config": m["mejor"]["nombre"], "MAE_validacion_2024": round(m["mejor"]["MAE"], 4),
                          "MAE_prueba_2025": round(m["metricas_prueba_2025"]["MAE"], 4),
                          "repeticiones": repeticiones})
    tabla = pd.DataFrame(filas)
    for busq in busquedas:
        sel = tabla.busqueda == busq
        base = tabla[sel & (tabla.modo == "secuencial")].iloc[0]
        for col, nombre in (("t_busqueda", "busqueda"), ("t_proceso", "proceso"), ("t_total", "total")):
            tabla.loc[sel, f"speedup_{nombre}"] = (base[col] / tabla.loc[sel, col]).round(3)
        tabla.loc[sel, "eficiencia_busqueda"] = (tabla.loc[sel, "speedup_busqueda"] / tabla.loc[sel, "workers"]).round(3)
    out = RESULTS / "ml_distribuido"
    out.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(out / "comparacion_rendimiento_ml.csv", index=False, encoding="utf-8")
    if "ampliada" in busquedas:
        graficar(tabla[tabla.busqueda == "ampliada"], out / "grafico_tiempos_ml.png")
    return tabla


def graficar(t, ruta):
    """Barras horizontales apiladas: inicialización (lanzar workers + cargar datos) vs cómputo."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    etiquetas = ["Secuencial" if m == "secuencial" else f"Distribuido · {w} workers"
                 for m, w in zip(t.modo, t.workers)]
    init, proc = t.t_init.to_numpy(), t.t_proceso.to_numpy()
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=200)
    fig.patch.set_facecolor(SUPERFICIE)
    ax.set_facecolor(SUPERFICIE)
    y = range(len(t))[::-1]
    alto = 0.5
    ax.barh(y, proc, height=alto, color=AZUL, label="Cómputo (búsqueda + modelo final + predicción)",
            edgecolor=SUPERFICIE, linewidth=2)
    ax.barh(y, init, left=proc, height=alto, color=NARANJA,
            label="Inicialización (lanzar workers y cargar datos)", edgecolor=SUPERFICIE, linewidth=2)
    for yi, p, i, sp in zip(y, proc, init, t.speedup_proceso):
        txt = f"{p + i:.1f} s" + ("" if sp == 1 else f"   ·   speedup cómputo ×{sp:.2f}")
        ax.text(p + i + 0.4, yi, txt, va="center", fontsize=9, color=TEXTO)
    ax.set_yticks(list(y), etiquetas, fontsize=9.5, color=TEXTO)
    ax.set_xlabel("Segundos (mediana de las repeticiones)", fontsize=9, color=TEXTO_2)
    ax.set_xlim(0, (proc + init).max() * 1.45)
    ax.tick_params(axis="x", colors=TEXTO_2, labelsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRILLA, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    n_cfg = int(t.configuraciones.iloc[0])
    ax.set_title(f"ML distribuido: búsqueda de hiperparámetros LightGBM ({n_cfg} configuraciones)",
                 fontsize=11, color=TEXTO, loc="left", pad=26)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.13), ncol=2, frameon=False, fontsize=8.5,
              labelcolor=TEXTO_2, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(ruta, facecolor=SUPERFICIE)
    plt.close(fig)
    return ruta

"""Particionamiento: plan por bloques de registros + análisis comparativo de estrategias."""
import pandas as pd


def limites(n_registros, n_particiones, i):
    """Límites [inicio, fin) de la partición i. Tamaños equilibrados (difieren a lo sumo en 1)."""
    base, resto = divmod(n_registros, n_particiones)
    inicio = i * base + min(i, resto)
    fin = inicio + base + (1 if i < resto else 0)
    return inicio, fin


def particionar(registros, n_particiones):
    """Divide la lista de registros en n bloques contiguos y equilibrados."""
    n = len(registros)
    return [registros[slice(*limites(n, n_particiones, i))] for i in range(n_particiones)]


def _lpt(tamanos, n_workers):
    """Asignación voraz (mayor carga primero) para simular el reparto estático a n workers."""
    cargas = [0] * n_workers
    for t in sorted(tamanos, reverse=True):
        cargas[cargas.index(min(cargas))] += t
    return cargas


def analizar_estrategias(df, n_bloques=16, n_workers=4):
    """Compara estrategias de particionamiento. df debe tener ano, semana, departamento, ubigeo."""
    n = len(df)
    estrategias = {
        "Departamento": df["departamento"].value_counts(),
        "Año": df["ano"].value_counts(),
        "Semana epidemiológica": df["semana"].value_counts(),
        "UBIGEO": df["ubigeo"].value_counts(),
        "Bloques de registros": pd.Series([limites(n, n_bloques, i)[1] - limites(n, n_bloques, i)[0]
                                           for i in range(n_bloques)]),
    }
    filas = []
    for nombre, s in estrategias.items():
        t = s.values.astype(float)
        cargas = _lpt(list(s.values), n_workers)
        filas.append({
            "estrategia": nombre,
            "particiones": len(s),
            "min_registros": int(t.min()),
            "max_registros": int(t.max()),
            "media_registros": round(float(t.mean()), 1),
            "max_sobre_media": round(float(t.max() / t.mean()), 2),
            "coef_variacion": round(float(t.std() / t.mean()), 3),
            "particiones_vacias": 0,
            f"desbalance_{n_workers}_workers": round(max(cargas) / (sum(cargas) / n_workers), 3),
        })
    return pd.DataFrame(filas), estrategias


def graficar(estrategias, ruta_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ejes = plt.subplots(2, 3, figsize=(16, 8))
    for ax, (nombre, s) in zip(ejes.ravel(), estrategias.items()):
        bloques = nombre == "Bloques de registros"
        s2 = s if bloques else s.sort_values(ascending=False).head(25)
        ax.bar(range(len(s2)), s2.values, color="#2F6F9F" if bloques else "#C9792B")
        ax.axhline(s.mean(), color="k", ls="--", lw=1, label=f"media = {s.mean():,.0f}")
        ax.set_title(f"{nombre} ({len(s)} particiones)")
        ax.set_xlabel("Bloque" if bloques else "Partición (ordenadas por tamaño)")
        ax.set_ylabel("Registros")
        ax.legend(fontsize=8)
    ejes.ravel()[-1].axis("off")
    fig.suptitle("Distribución de carga según estrategia de particionamiento", fontsize=14)
    fig.tight_layout()
    fig.savefig(ruta_png, dpi=140)
    plt.close(fig)

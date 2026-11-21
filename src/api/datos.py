"""Acceso a los resultados ya validados del proyecto (data/reports, results). Solo lectura.

Los archivos se leen una vez y se guardan en memoria (lru_cache). Todos los totales servidos
provienen de los CSV generados por los notebooks 05/06 y por el módulo distribuido.
"""
from functools import lru_cache

import pandas as pd

from src.distributed.config import ROOT

REPORTS = ROOT / "data" / "reports"
RESULTS = ROOT / "results"


@lru_cache(maxsize=None)
def tabla(nombre, carpeta=None):
    """Lee un CSV de data/reports (o de la carpeta indicada) con códigos geográficos como texto."""
    ruta = (carpeta or REPORTS) / f"{nombre}.csv"
    if not ruta.exists():
        raise FileNotFoundError(f"No existe {ruta.relative_to(ROOT)}")
    return pd.read_csv(ruta, encoding="utf-8-sig", dtype={"ubigeo": str})


def registros(df):
    """DataFrame -> lista de dicts JSON-serializable (sin NaN)."""
    return df.astype(object).where(df.notna(), None).to_dict(orient="records")


def anios():
    return sorted(int(a) for a in tabla("casos_por_anio")["ano"].unique())


def departamentos():
    return sorted(tabla("casos_por_departamento")["departamento"].unique().tolist())


def kpis():
    k = tabla("kpis_dashboard").iloc[0].to_dict()
    return {c: (v.item() if hasattr(v, "item") else v) for c, v in k.items()}


def evolucion_anual(departamento=None):
    if departamento:
        df = tabla("casos_por_departamento")
        df = df[df.departamento == departamento].drop(columns="departamento")
        base = pd.DataFrame({"ano": anios()})
        df = base.merge(df, on="ano", how="left").fillna(0)
    else:
        df = tabla("casos_por_anio")
    return registros(df.sort_values("ano").astype({c: int for c in df.columns if c != "ano"}))


def evolucion_semanal(ano):
    df = tabla("casos_por_semana")
    return registros(df[df.ano == ano].sort_values("semana"))


def ranking_departamentos(ano=None):
    df = tabla("casos_por_departamento")
    if ano:
        df = df[df.ano == ano]
    df = df.groupby("departamento", as_index=False)[["total_notificaciones", "casos_confirmados",
                                                     "casos_probables"]].sum()
    return registros(df.sort_values("total_notificaciones", ascending=False))


def demografia(ano=None):
    sexo = tabla("casos_por_sexo")
    edad = tabla("casos_por_edad").copy()
    if ano:
        sexo, edad = sexo[sexo.ano == ano], edad[edad.ano == ano]
    sexo = sexo.groupby("sexo", as_index=False)[["total_notificaciones", "casos_confirmados"]].sum()
    # Edad en años (meses y días -> años); se excluyen las edades anómalas > 120, como en el notebook 04
    # Años cumplidos (54 meses = 4 años), como en el notebook 04
    edad["anios"] = (edad.edad / edad.tipo_edad.map({"A": 1, "M": 12, "D": 365}).fillna(1)).apply(int)
    edad = edad[edad.anios <= 120]
    cortes = [-1, 0, 4, 11, 17, 29, 59, 200]
    grupos = ["< 1", "1–4", "5–11", "12–17", "18–29", "30–59", "60 +"]
    edad["grupo"] = pd.cut(edad.anios, cortes, labels=grupos)
    edad = edad.groupby("grupo", observed=False, as_index=False)["total_notificaciones"].sum()
    return {"sexo": registros(sexo), "edad": registros(edad.astype({"grupo": str}))}


def incidencia(ano):
    df = tabla("incidencia_departamento_anio")
    return registros(df[df.ano == ano].sort_values("incidencia_por_100mil", ascending=False))


def incidencia_serie(departamento):
    df = tabla("incidencia_departamento_anio")
    return registros(df[df.departamento == departamento].sort_values("ano"))


def tendencias():
    return registros(tabla("tendencias_recientes").sort_values("incidencia_2025", ascending=False))


def ml_resumen():
    met = tabla("metricas_modelos_ml")
    imp = tabla("importancia_variables_lightgbm").sort_values("ganancia_pct", ascending=False)
    return {"metricas": registros(met), "importancia": registros(imp)}


def predicciones_2025(departamento=None):
    df = tabla("predicciones_dengue_2025")
    if departamento:
        df = df[df.departamento == departamento]
    semanal = df.groupby("semana", as_index=False)[["casos_reales", "casos_predichos_lightgbm",
                                                    "casos_predichos_baseline"]].sum()
    df = df.assign(error_abs=(df.casos_reales - df.casos_predichos_lightgbm).abs())
    por_distrito = (df.groupby(["departamento", "provincia", "distrito", "ubigeo"], as_index=False)
                    .agg(semanas=("semana", "count"), casos_reales=("casos_reales", "sum"),
                         casos_predichos=("casos_predichos_lightgbm", "sum"), mae=("error_abs", "mean"))
                    .sort_values("casos_reales", ascending=False))
    return {"semanal": registros(semanal.round(2)), "distritos": registros(por_distrito.round(2)),
            "puntos": registros(df[["casos_reales", "casos_predichos_lightgbm", "distrito",
                                    "departamento", "semana"]].round(2))}


def predicciones_2026():
    df = tabla("predicciones_dengue_2026_semana1").sort_values("casos_predichos", ascending=False)
    return registros(df.round(2))


def benchmarks():
    mr = tabla("comparacion_rendimiento", RESULTS / "benchmarks")
    part = tabla("analisis_particionamiento", RESULTS / "benchmarks")
    ml = tabla("comparacion_rendimiento_ml", RESULTS / "ml_distribuido")
    return {"mapreduce": registros(mr), "particionamiento": registros(part), "ml": registros(ml)}

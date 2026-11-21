"""Servicio del modelo LightGBM de producción (entrenado con 2000-2025 en el notebook 06).

Construye las 14 variables exactamente como el notebook 06:
  lag_1..lag_4 = casos confirmados de las 4 semanas anteriores (lag_1 = la más reciente)
  media_movil_4 = promedio de los 4 lags; tendencia_4 = lag_1 - lag_4
  semana_sin / semana_cos = codificación cíclica de la semana (periodo 53)
  departamento, provincia, distrito, ubigeo = categorías del modelo de producción
"""
import json
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd
from pandas.api.types import CategoricalDtype

from src.distributed.config import ROOT

from .datos import tabla

MODELOS = ROOT / "models"


@lru_cache(maxsize=1)
def cargar():
    modelo = joblib.load(MODELOS / "lightgbm_dengue_produccion.pkl")
    meta = json.loads((MODELOS / "lightgbm_dengue_produccion_metadata.json").read_text(encoding="utf-8"))
    return modelo, meta


@lru_cache(maxsize=1)
def panel():
    """Panel distrito-semana (datos_ml_distrito_semana.csv), ordenado cronológicamente."""
    df = tabla("datos_ml_distrito_semana")
    return df.sort_values(["ubigeo", "ano", "semana"]).reset_index(drop=True)


def distritos():
    """Distritos que el modelo conoce, con su última semana registrada."""
    _, meta = cargar()
    conocidos = set(meta["categorias"]["ubigeo"])
    df = panel()
    ult = df.groupby("ubigeo").tail(1)
    tot = df.groupby("ubigeo", as_index=False)["casos_confirmados"].sum().rename(
        columns={"casos_confirmados": "casos_historicos"})
    ult = ult.merge(tot, on="ubigeo")
    ult = ult[ult.ubigeo.isin(conocidos)]
    cols = ["ubigeo", "departamento", "provincia", "distrito", "ano", "semana", "casos_historicos"]
    return ult[cols].rename(columns={"ano": "ultimo_ano", "semana": "ultima_semana"}).sort_values(
        "casos_historicos", ascending=False)


def historial(ubigeo, n=16):
    df = panel()
    h = df[df.ubigeo == ubigeo].tail(n)
    if h.empty:
        raise KeyError(f"UBIGEO {ubigeo} sin historial")
    return h[["ano", "semana", "casos_confirmados", "total_notificaciones"]]


def semanas_consecutivas(h):
    """True si las 4 últimas filas son semanas consecutivas del mismo año (criterio del notebook 06)."""
    u = h.tail(4)
    return len(u) == 4 and u.ano.nunique() == 1 and (u.semana.diff().dropna() == 1).all()


def siguiente_semana(ano, semana):
    return (ano + 1, 1) if semana >= 53 else (ano, semana + 1)


def predecir(ubigeo, ano, semana, lags):
    """lags = [lag_1, lag_2, lag_3, lag_4] (lag_1 = semana inmediatamente anterior)."""
    modelo, meta = cargar()
    info = panel()[panel().ubigeo == ubigeo]
    if info.empty:
        raise KeyError(f"UBIGEO {ubigeo} no existe en el panel")
    fila0 = info.iloc[-1]
    l1, l2, l3, l4 = (float(x) for x in lags)
    x = pd.DataFrame([{
        "ano": int(ano), "semana": int(semana), "lag_1": l1, "lag_2": l2, "lag_3": l3, "lag_4": l4,
        "media_movil_4": (l1 + l2 + l3 + l4) / 4, "tendencia_4": l1 - l4,
        "semana_sin": np.sin(2 * np.pi * semana / 53), "semana_cos": np.cos(2 * np.pi * semana / 53),
        "departamento": fila0.departamento, "provincia": fila0.provincia, "distrito": fila0.distrito,
        "ubigeo": ubigeo}])[meta["features"]]
    for col in meta["features_categoricas"]:
        x[col] = x[col].astype(CategoricalDtype(categories=meta["categorias"][col]))
    pred = float(np.clip(modelo.predict(x)[0], 0, None))
    return {"ubigeo": ubigeo, "departamento": fila0.departamento, "provincia": fila0.provincia,
            "distrito": fila0.distrito, "ano": int(ano), "semana": int(semana),
            "variables": {k: (v.item() if hasattr(v, "item") else v) for k, v in
                          x.iloc[0].astype(object).to_dict().items()},
            "casos_predichos": round(pred, 2), "casos_predichos_redondeados": int(round(pred))}


def prediccion_siguiente(ubigeo):
    """Predice la semana siguiente a la última registrada usando sus 4 semanas previas reales."""
    h = historial(ubigeo)
    ult = h.iloc[-1]
    ano, semana = siguiente_semana(int(ult.ano), int(ult.semana))
    lags = h.casos_confirmados.tail(4).tolist()[::-1]
    r = predecir(ubigeo, ano, semana, lags)
    r["historial_consecutivo"] = bool(semanas_consecutivas(h))
    return r

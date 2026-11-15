"""Lectura del CSV como lista de registros (tuplas) con el mismo orden de campos en todos los modos."""
import time
import pandas as pd
from .config import USECOLS


def leer_dataframe(csv_path):
    """Lee solo las columnas necesarias. Todo como texto para no alterar UBIGEO ni códigos."""
    df = pd.read_csv(csv_path, usecols=USECOLS, dtype=str, keep_default_na=False,
                     encoding="utf-8-sig")
    df["ano"] = df["ano"].astype(int)
    df["semana"] = df["semana"].astype(int)
    return df[USECOLS]


def leer_registros(csv_path):
    """Devuelve (registros, segundos_lectura). Cada registro es una tupla en el orden USECOLS."""
    t0 = time.perf_counter()
    df = leer_dataframe(csv_path)
    registros = list(zip(*(df[c].tolist() for c in USECOLS)))
    del df
    return registros, time.perf_counter() - t0

"""Configuración central del módulo del Integrante 4 (procesamiento paralelo y distribuido)."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("EPIDEMIA_ROOT", Path(__file__).resolve().parents[2]))
RESULTS = Path(os.environ.get("DENGUE_RESULTS", ROOT / "results"))

# Orden de búsqueda del CSV (el primero que exista). Se puede forzar con --csv o con la variable DENGUE_CSV.
CSV_CANDIDATES = [
    ROOT / "data" / "processed" / "dengue_geografia_limpia.csv",
    ROOT / "data" / "processed" / "dengue_limpio.csv",
    ROOT / "data" / "raw" / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv",
    ROOT / "data" / "raw" / "dengue_original.csv",
    ROOT / "data" / "dengue_limpio.csv",
]
# Dataset de Machine Learning (generado por el notebook 06 y versionado en GitHub).
ML_CSV = Path(os.environ.get("DENGUE_ML_CSV", ROOT / "data" / "reports" / "dataset_ml_entrenamiento.csv"))

REFERENCIA_CANDIDATES = [
    ROOT / "data" / "analysis" / "referencia_procesamiento_distribuido.csv",
    ROOT / "data" / "reports" / "referencia_procesamiento_distribuido.csv",  # salida local del notebook 05
    ROOT / "data" / "referencia_procesamiento_distribuido.csv",
]

# Columnas necesarias para las operaciones (se leen solo estas para ahorrar memoria).
USECOLS = ["ano", "semana", "departamento", "diagnostic", "tipo_dx", "ubigeo"]

# Valores validados por los Integrantes 2 y 3 (deben mantenerse exactamente).
ESPERADO = {
    "total_notificaciones": 1_065_274,
    "casos_confirmados": 955_112,
    "casos_probables": 110_162,
    "filas_anio_departamento": 433,
}

N_PARTICIONES = 16
WORKER_BASE_PORT = 5001


def resolver_csv(ruta=None):
    if ruta:
        p = Path(ruta)
        if not p.exists():
            raise FileNotFoundError(f"No existe el CSV indicado: {p}")
        return p
    env = os.environ.get("DENGUE_CSV")
    if env and Path(env).exists():
        return Path(env)
    for p in CSV_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError(
        "No se encontró el CSV. Colócalo en data/processed/dengue_limpio.csv "
        "(o en data/raw/) o usa --csv RUTA."
    )


def resolver_referencia():
    for p in REFERENCIA_CANDIDATES:
        if p.exists():
            return p
    return None

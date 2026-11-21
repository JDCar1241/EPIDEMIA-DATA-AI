"""Machine Learning distribuido (Semana 11 del sílabo): entrenamiento y predicción de LightGBM
repartidos entre los workers TCP del Master–Workers.

Reproduce exactamente el procedimiento del notebook 06 (Integrante 5):
  1. Búsqueda de hiperparámetros: cada configuración se entrena con 2000-2023 y se valida con 2024
     (early stopping, MAE). Cada configuración es una TAREA independiente -> paralelismo de tareas.
  2. Modelo final: la mejor configuración se reentrena con 2000-2024 usando su mejor iteración.
  3. Predicción 2025: el modelo (texto LightGBM) se envía a los workers y cada uno predice
     un bloque de distritos -> paralelismo de datos. El coordinador consolida.

Las funciones de este módulo son puras (no conocen sockets): las usan tanto el modo secuencial
como el worker, por eso ambos modos producen exactamente el mismo resultado.
"""
import itertools
import time
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from pandas.api.types import CategoricalDtype

from .partitioning import limites

FEATURES_NUM = ["ano", "semana", "lag_1", "lag_2", "lag_3", "lag_4",
                "media_movil_4", "tendencia_4", "semana_sin", "semana_cos"]
FEATURES_CAT = ["departamento", "provincia", "distrito", "ubigeo"]
FEATURES = FEATURES_NUM + FEATURES_CAT
OBJETIVO = "casos_confirmados"

# Parámetros fijos del notebook 06.
PARAMS_BASE = dict(objective="regression_l1", subsample=0.9, colsample_bytree=0.9,
                   random_state=42, verbosity=-1)
N_ESTIMATORS_BUSQUEDA = 1500
EARLY_STOPPING = 50

# Las 5 configuraciones evaluadas en el notebook 06 (celda "PASO 18").
CONFIGS_NOTEBOOK = [
    {"nombre": "Modelo inicial", "num_leaves": 31, "learning_rate": 0.05, "min_child_samples": 20, "reg_lambda": 0.0},
    {"nombre": "Menos hojas", "num_leaves": 15, "learning_rate": 0.05, "min_child_samples": 20, "reg_lambda": 0.0},
    {"nombre": "Más hojas", "num_leaves": 63, "learning_rate": 0.05, "min_child_samples": 20, "reg_lambda": 0.0},
    {"nombre": "Mayor regularización", "num_leaves": 31, "learning_rate": 0.05, "min_child_samples": 30, "reg_lambda": 1.0},
    {"nombre": "Learning rate menor", "num_leaves": 31, "learning_rate": 0.03, "min_child_samples": 20, "reg_lambda": 0.5},
]

# Resultado oficial del notebook 06, usado para validar que la versión distribuida lo reproduce.
REFERENCIA_NOTEBOOK = {"num_leaves": 63, "learning_rate": 0.05, "min_child_samples": 20,
                       "reg_lambda": 0.0, "mejor_iteracion": 207, "MAE_validacion_2024": 9.6664,
                       "MAE_prueba_2025": 3.3498}

CLAVES_CONFIG = ("num_leaves", "learning_rate", "min_child_samples", "reg_lambda")


def configs_ampliadas():
    """Las 5 del notebook + una rejilla 4x3x2 (sin duplicados): carga suficiente para distribuir."""
    vistas = {tuple(c[k] for k in CLAVES_CONFIG) for c in CONFIGS_NOTEBOOK}
    out = list(CONFIGS_NOTEBOOK)
    for hojas, lr, (mcs, lam) in itertools.product([15, 31, 63, 127], [0.03, 0.05, 0.1],
                                                   [(20, 0.0), (30, 1.0)]):
        if (hojas, lr, mcs, lam) in vistas:
            continue
        out.append({"nombre": f"hojas={hojas} lr={lr} mcs={mcs} lambda={lam}", "num_leaves": hojas,
                    "learning_rate": lr, "min_child_samples": mcs, "reg_lambda": lam})
    return out


def obtener_configs(busqueda):
    if busqueda == "notebook":
        return list(CONFIGS_NOTEBOOK)
    if busqueda == "ampliada":
        return configs_ampliadas()
    raise ValueError(f"búsqueda desconocida: {busqueda}")


def _categorizar(X_ref, *otros):
    """Categorías definidas SOLO con X_ref (igual que el notebook) y aplicadas al resto."""
    salida = [X_ref.copy()] + [o.copy() for o in otros]
    for col in FEATURES_CAT:
        tipo = CategoricalDtype(categories=X_ref[col].dropna().unique())
        for X in salida:
            X[col] = X[col].astype(tipo)
    return salida


class DatosML:
    """Carga dataset_ml_entrenamiento.csv y prepara las divisiones cronológicas del notebook 06."""

    def __init__(self, csv):
        t0 = time.perf_counter()
        df = pd.read_csv(csv, dtype={c: "string" for c in FEATURES_CAT}, encoding="utf-8-sig")
        self.csv = str(csv)
        self.filas = len(df)
        train, val = df[df.ano <= 2023], df[df.ano == 2024]
        train_fin, test = df[df.ano <= 2024], df[df.ano == 2025]
        # Búsqueda: categorías de 2000-2023
        self.X_train, self.X_val = _categorizar(train[FEATURES], val[FEATURES])
        self.y_train, self.y_val = train[OBJETIVO].to_numpy(), val[OBJETIVO].to_numpy()
        # Modelo final: categorías de 2000-2024
        self.X_train_fin, self.X_test = _categorizar(train_fin[FEATURES], test[FEATURES])
        self.y_train_fin, self.y_test = train_fin[OBJETIVO].to_numpy(), test[OBJETIVO].to_numpy()
        self.id_test = test[["departamento", "provincia", "distrito", "ubigeo", "ano", "semana"]].reset_index(drop=True)
        # Distritos de 2025 en orden de aparición: unidad de reparto de la predicción
        self.distritos_test = list(dict.fromkeys(self.id_test["ubigeo"].tolist()))
        self.segundos_carga = time.perf_counter() - t0

    def resumen(self):
        return {"filas": self.filas, "train": len(self.y_train), "validacion": len(self.y_val),
                "train_final": len(self.y_train_fin), "prueba": len(self.y_test),
                "distritos_prueba": len(self.distritos_test),
                "segundos_carga": round(self.segundos_carga, 4)}

    def filas_bloque(self, i, n):
        """Índices de filas de prueba cuyos distritos caen en el bloque i de n."""
        a, b = limites(len(self.distritos_test), n, i)
        bloque = set(self.distritos_test[a:b])
        return np.flatnonzero(self.id_test["ubigeo"].isin(bloque).to_numpy())


def metricas(y, p):
    err = y - p
    return {"MAE": float(np.mean(np.abs(err))), "RMSE": float(np.sqrt(np.mean(err ** 2))),
            "R2": float(1 - np.sum(err ** 2) / np.sum((y - y.mean()) ** 2))}


def entrenar_config(datos, config, n_jobs=1):
    """TAREA de la búsqueda: entrena una configuración con early stopping y la evalúa en 2024."""
    t0 = time.perf_counter()
    m = lgb.LGBMRegressor(n_estimators=N_ESTIMATORS_BUSQUEDA, n_jobs=n_jobs, **PARAMS_BASE,
                          **{k: config[k] for k in CLAVES_CONFIG})
    with warnings.catch_warnings():
        # LightGBM >= 4.6 avisa que eval_set cambiará de nombre; se mantiene por compatibilidad con Colab.
        warnings.simplefilter("ignore", category=FutureWarning)
        warnings.filterwarnings("ignore", message=".*eval_set.*")
        m.fit(datos.X_train, datos.y_train, eval_set=[(datos.X_val, datos.y_val)], eval_metric="mae",
              categorical_feature=FEATURES_CAT,
              callbacks=[lgb.early_stopping(stopping_rounds=EARLY_STOPPING, verbose=False)])
    met = metricas(datos.y_val, m.predict(datos.X_val))
    return {**config, "mejor_iteracion": int(m.best_iteration_), **met,
            "segundos": time.perf_counter() - t0}


def elegir_mejor(resultados):
    """Menor MAE de validación; desempate determinista por el orden original de la configuración."""
    return min(resultados, key=lambda r: (r["MAE"], r["orden"]))


def entrenar_final(datos, config, n_iter, n_jobs=1):
    """Reentrena la mejor configuración con 2000-2024. Devuelve el modelo como texto LightGBM
    (incluye el mapeo de categorías de pandas), apto para enviarse por la red."""
    t0 = time.perf_counter()
    m = lgb.LGBMRegressor(n_estimators=n_iter, n_jobs=n_jobs, **PARAMS_BASE,
                          **{k: config[k] for k in CLAVES_CONFIG})
    m.fit(datos.X_train_fin, datos.y_train_fin, categorical_feature=FEATURES_CAT)
    return m.booster_.model_to_string(), time.perf_counter() - t0


def cargar_modelo(texto):
    return lgb.Booster(model_str=texto)


def predecir_bloque(datos, booster, i, n, n_jobs=1):
    """TAREA de predicción: predice los distritos del bloque i de n (mínimo 0 casos)."""
    t0 = time.perf_counter()
    idx = datos.filas_bloque(i, n)
    pred = np.clip(booster.predict(datos.X_test.iloc[idx], num_threads=n_jobs), 0, None)
    return {"bloque": i, "indices": idx.tolist(), "pred": pred.tolist(),
            "distritos": int(datos.id_test["ubigeo"].iloc[idx].nunique()),
            "segundos": time.perf_counter() - t0}


def consolidar_predicciones(datos, bloques):
    """REDUCE de la predicción: reordena los bloques según el índice original de cada fila."""
    pred = np.full(len(datos.y_test), np.nan)
    for b in bloques:
        pred[np.asarray(b["indices"], dtype=int)] = b["pred"]
    if np.isnan(pred).any():
        raise RuntimeError(f"Faltan {int(np.isnan(pred).sum())} predicciones por consolidar")
    tabla = datos.id_test.copy()
    tabla["casos_reales"] = datos.y_test
    tabla["casos_predichos_lightgbm"] = pred
    return tabla, metricas(datos.y_test, pred)

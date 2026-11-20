"""Pruebas del Machine Learning distribuido (LightGBM sobre los workers TCP).

Usan el dataset real versionado data/reports/dataset_ml_entrenamiento.csv (generado por el
notebook 06). Ejecutar:  python -m pytest tests/test_ml_distribuido.py -v
"""
import threading
import time

import pytest

from src.distributed import ml_distribuido as ml
from src.distributed import ml_job
from src.distributed.config import ML_CSV
from src.distributed.distributed import MotorDistribuido

pytestmark = pytest.mark.skipif(not ML_CSV.exists(), reason="falta dataset_ml_entrenamiento.csv")

PUERTO = 5301  # distinto de los puertos por defecto para no chocar con otras ejecuciones


@pytest.fixture(scope="module")
def secuencial():
    return ml_job.correr_secuencial(busqueda="notebook", n_bloques=4)


def test_secuencial_reproduce_notebook(secuencial):
    prob, misma = ml_job.validar(secuencial, "notebook")
    assert misma and prob == []
    assert secuencial["mejor"]["mejor_iteracion"] == 207
    assert round(secuencial["metricas_prueba_2025"]["MAE"], 4) == 3.3498


def test_distribuido_equivale_a_secuencial(secuencial):
    d = ml_job.correr_distribuido(busqueda="notebook", n_bloques=4, n_workers=2)
    assert d["n_workers"] == 2 and d["fallos"] == []
    # Misma búsqueda (salvo tiempos), misma configuración ganadora y predicciones idénticas
    quitar = lambda rs: [{k: v for k, v in r.items() if k != "segundos"} for r in rs]
    assert quitar(d["busqueda"]) == quitar(secuencial["busqueda"])
    assert d["mejor"]["nombre"] == secuencial["mejor"]["nombre"]
    assert d["predicciones"].equals(secuencial["predicciones"])
    # Todas las tareas se ejecutaron en workers (procesos distintos del coordinador)
    assert {l["fase"] for l in d["log"]} == {"busqueda", "modelo_final", "prediccion"}
    assert len({l["pid_worker"] for l in d["log"] if l["fase"] == "busqueda"}) == 2


def test_bloques_de_distritos_sin_perdida_ni_duplicados():
    datos = ml.DatosML(ML_CSV)
    for n in (1, 3, 4, 8):
        idx = sorted(i for b in range(n) for i in datos.filas_bloque(b, n))
        assert idx == list(range(len(datos.y_test)))


def test_tolerancia_a_fallos_worker_muere_durante_entrenamiento():
    """Se mata un worker mientras entrena: su configuración vuelve a la cola y la termina otro."""
    motor = MotorDistribuido(None, n_workers=2, base_port=PUERTO)
    try:
        motor.iniciar(cargar=False)
        coord = motor.coord
        coord.difundir(cmd="ml_load", csv=str(ML_CSV))
        configs = [{**c, "orden": k} for k, c in enumerate(ml.CONFIGS_NOTEBOOK)]
        victima = motor.procs[0]
        threading.Thread(target=lambda: (time.sleep(0.5), victima.kill()), daemon=True).start()
        resp, log, errores = coord.repartir("ml_train", [{"config": c} for c in configs])
    finally:
        motor.cerrar()
    assert len(errores) == 1                       # se detectó exactamente un fallo
    assert len(resp) == len(configs)               # y aun así se completaron todas las tareas
    assert {r["resultado"]["orden"] for r in resp} == set(range(len(configs)))
    mejor = ml.elegir_mejor([r["resultado"] for r in resp])
    assert mejor["nombre"] == "Más hojas" and mejor["mejor_iteracion"] == 207

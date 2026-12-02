"""Pruebas de la API REST (src/api). Ejecutar: python -m pytest tests/test_api.py -v"""
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.distributed.config import ROOT

c = TestClient(app)


def test_kpis_y_totales_coinciden():
    k = c.get("/api/kpis").json()
    assert (k["total_notificaciones"], k["casos_confirmados"], k["casos_probables"]) == (1_065_274, 955_112, 110_162)
    anual = c.get("/api/evolucion/anual").json()
    assert sum(a["total_notificaciones"] for a in anual) == 1_065_274


def test_filtro_por_departamento_y_anio():
    piura = c.get("/api/evolucion/anual", params={"departamento": "PIURA"}).json()
    assert len(piura) == 26 and sum(a["total_notificaciones"] for a in piura) == 239_078
    ranking = c.get("/api/departamentos", params={"ano": 2024}).json()
    assert sum(r["total_notificaciones"] for r in ranking) == 271_531


def test_demografia_reproduce_grupos_del_notebook_04():
    edad = [g["total_notificaciones"] for g in c.get("/api/demografia").json()["edad"]]
    assert edad == [6968, 41858, 127939, 146794, 247616, 401017, 93070]


def test_incidencia_2024():
    inc = c.get("/api/incidencia", params={"ano": 2024}).json()
    assert len(inc) == 25 and inc[0]["departamento"] == "ICA" and inc[0]["incidencia_por_100mil"] == 2862.25
    assert c.get("/api/incidencia/no-existe").status_code == 404


def test_modelo_reproduce_predicciones_2026():
    ref = pd.read_csv(ROOT / "data/reports/predicciones_dengue_2026_semana1.csv", dtype={"ubigeo": str})
    for _, r in ref.iterrows():
        p = c.get(f"/api/ml/distritos/{r.ubigeo}").json()["prediccion"]
        assert (p["ano"], p["semana"]) == (2026, 1)
        assert p["casos_predichos"] == pytest.approx(r.casos_predichos, abs=0.01)


def test_predecir_valida_entradas():
    ok = c.post("/api/ml/predecir", json={"ubigeo": "220101", "ano": 2026, "semana": 1, "lags": [39, 26, 25, 20]})
    assert ok.status_code == 200 and ok.json()["casos_predichos"] == pytest.approx(38.89, abs=0.01)
    assert c.post("/api/ml/predecir", json={"ubigeo": "220101", "ano": 2026, "semana": 1, "lags": [1, 2]}).status_code == 422
    assert c.post("/api/ml/predecir", json={"ubigeo": "220101", "ano": 2026, "semana": 1, "lags": [-1, 0, 0, 0]}).status_code == 422
    assert c.post("/api/ml/predecir", json={"ubigeo": "999999", "ano": 2026, "semana": 1, "lags": [1, 1, 1, 1]}).status_code == 404


def test_ejecuciones_validan_parametros():
    assert c.post("/api/distribuido/ejecuciones", json={"tipo": "ml", "modo": "paralelo"}).status_code == 422
    assert c.post("/api/distribuido/ejecuciones", json={"tipo": "otro", "modo": "secuencial"}).status_code == 422
    assert c.get("/api/distribuido/ejecuciones/inexistente").status_code == 404


def test_benchmarks():
    b = c.get("/api/distribuido/benchmarks").json()
    assert len(b["mapreduce"]) == 5 and len(b["particionamiento"]) == 5 and len(b["ml"]) == 6


def test_config_y_limite_de_workers(monkeypatch):
    from src.api import trabajos
    conf = c.get("/api/config").json()
    assert set(conf) == {"max_workers", "distribuido_disponible", "mapreduce_disponible"}
    monkeypatch.setattr(trabajos, "MAX_WORKERS", 1)  # como en Render gratuito (EPIDEMIA_MAX_WORKERS=1)
    assert c.get("/api/config").json()["distribuido_disponible"] is False
    r = c.post("/api/distribuido/ejecuciones", json={"tipo": "ml", "modo": "distribuido", "workers": 2})
    assert r.status_code == 422 and "secuenciales" in r.json()["detail"]

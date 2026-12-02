"""API REST de EPIDEMIA DATA AI (FastAPI).

Ejecutar desde la raíz del repositorio:
    uvicorn src.api.main:app --reload --port 8000
Documentación interactiva: http://localhost:8000/docs
Si existe frontend/dist (npm run build), la API también sirve el dashboard en http://localhost:8000/
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.distributed.config import ROOT

from . import datos, modelo, trabajos

app = FastAPI(title="EPIDEMIA DATA AI – API",
              description="Análisis, incidencia, predicción y cómputo distribuido del dengue en el Perú (2000–2025).",
              version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])


def _404(e):
    raise HTTPException(status_code=404, detail=str(e))


# ---------------- Panorama ----------------
@app.get("/api/salud", tags=["general"])
def salud():
    return {"estado": "ok"}


@app.get("/api/config", tags=["general"])
def configuracion():
    return trabajos.config()


@app.get("/api/filtros", tags=["general"])
def filtros():
    return {"anios": datos.anios(), "departamentos": datos.departamentos()}


@app.get("/api/kpis", tags=["panorama"])
def kpis():
    return datos.kpis()


@app.get("/api/evolucion/anual", tags=["panorama"])
def evolucion_anual(departamento: str | None = None):
    return datos.evolucion_anual(departamento)


@app.get("/api/evolucion/semanal", tags=["panorama"])
def evolucion_semanal(ano: int = Query(..., ge=2000, le=2025)):
    return datos.evolucion_semanal(ano)


@app.get("/api/departamentos", tags=["panorama"])
def ranking_departamentos(ano: int | None = Query(None, ge=2000, le=2025)):
    return datos.ranking_departamentos(ano)


@app.get("/api/demografia", tags=["panorama"])
def demografia(ano: int | None = Query(None, ge=2000, le=2025)):
    return datos.demografia(ano)


# ---------------- Incidencia ----------------
@app.get("/api/incidencia", tags=["incidencia"])
def incidencia(ano: int = Query(2024, ge=2000, le=2025)):
    return datos.incidencia(ano)


@app.get("/api/incidencia/{departamento}", tags=["incidencia"])
def incidencia_departamento(departamento: str):
    serie = datos.incidencia_serie(departamento.upper())
    if not serie:
        _404(f"Departamento {departamento} no encontrado")
    return serie


@app.get("/api/tendencias", tags=["incidencia"])
def tendencias():
    return datos.tendencias()


# ---------------- Machine Learning ----------------
@app.get("/api/ml/resumen", tags=["machine learning"])
def ml_resumen():
    return datos.ml_resumen()


@app.get("/api/ml/predicciones-2025", tags=["machine learning"])
def predicciones_2025(departamento: str | None = None):
    return datos.predicciones_2025(departamento)


@app.get("/api/ml/predicciones-2026", tags=["machine learning"])
def predicciones_2026():
    return datos.predicciones_2026()


@app.get("/api/ml/distritos", tags=["machine learning"])
def ml_distritos():
    return datos.registros(modelo.distritos())


@app.get("/api/ml/distritos/{ubigeo}", tags=["machine learning"])
def ml_distrito(ubigeo: str):
    try:
        h = modelo.historial(ubigeo)
        return {"historial": datos.registros(h), "prediccion": modelo.prediccion_siguiente(ubigeo)}
    except KeyError as e:
        _404(e)


class EntradaPrediccion(BaseModel):
    ubigeo: str = Field(..., examples=["220101"])
    ano: int = Field(..., ge=2000, le=2030)
    semana: int = Field(..., ge=1, le=53)
    lags: list[float] = Field(..., min_length=4, max_length=4,
                              description="Casos confirmados de las 4 semanas previas: [lag_1 (más reciente), lag_2, lag_3, lag_4]")


@app.post("/api/ml/predecir", tags=["machine learning"])
def predecir(e: EntradaPrediccion):
    if any(x < 0 for x in e.lags):
        raise HTTPException(422, "Los casos no pueden ser negativos")
    try:
        return modelo.predecir(e.ubigeo, e.ano, e.semana, e.lags)
    except KeyError as err:
        _404(err)


# ---------------- Cómputo distribuido ----------------
@app.get("/api/distribuido/benchmarks", tags=["cómputo distribuido"])
def benchmarks():
    return datos.benchmarks()


class EntradaEjecucion(BaseModel):
    tipo: str = Field(..., examples=["mapreduce"], description="mapreduce | ml")
    modo: str = Field(..., examples=["distribuido"], description="secuencial | paralelo | distribuido")
    workers: int = Field(4, ge=1, le=64)
    busqueda: str = Field("notebook", description="ML: notebook (5 configuraciones) | ampliada (25)")


@app.post("/api/distribuido/ejecuciones", tags=["cómputo distribuido"], status_code=202)
def lanzar(e: EntradaEjecucion):
    if e.busqueda not in ("notebook", "ampliada"):
        raise HTTPException(422, "busqueda debe ser 'notebook' o 'ampliada'")
    try:
        return trabajos.lanzar(e.tipo, e.modo, e.workers, e.busqueda)
    except ValueError as err:
        raise HTTPException(422, str(err))
    except RuntimeError as err:
        raise HTTPException(409, str(err))


@app.get("/api/distribuido/ejecuciones/{tid}", tags=["cómputo distribuido"])
def estado(tid: str):
    try:
        return trabajos.estado(tid)
    except KeyError:
        _404(f"Ejecución {tid} no encontrada")


# ---------------- Frontend compilado (opcional) ----------------
DIST = ROOT / "frontend" / "dist"
if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{ruta:path}", include_in_schema=False)
    def spa(ruta: str):
        archivo = DIST / ruta
        if ruta and archivo.is_file() and DIST in archivo.resolve().parents:
            return FileResponse(archivo)
        return FileResponse(DIST / "index.html")

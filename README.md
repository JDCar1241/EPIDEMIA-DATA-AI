# EPIDEMIA DATA AI

**Plataforma distribuida para el análisis y predicción de la incidencia del dengue en el Perú mediante Machine Learning.**

## Descripción

EPIDEMIA DATA AI es un proyecto académico que busca analizar información histórica de vigilancia epidemiológica del dengue en el Perú, aplicar técnicas de procesamiento paralelo y distribuido y desarrollar modelos de Machine Learning para predecir casos futuros.

## Fuente de datos

- Fuente: MINSA / CDC Perú.
- Periodo: 2000–2025.
- Dataset: Vigilancia Epidemiológica de dengue.
- [Consultar dataset oficial](https://www.datosabiertos.gob.pe/dataset/vigilancia-epidemiol%C3%B3gica-de-dengue/resource/79e21c8d-3a94-4ac5-b234-bace71fe9675).

## Tecnologías

- Python 3.12, Pandas y NumPy
- MapReduce propio: secuencial, `multiprocessing` y Master–Workers sobre sockets TCP
- PySpark (modo local)
- LightGBM (entrenamiento y predicción también distribuidos entre los workers)
- FastAPI + Uvicorn (API REST)
- React + Vite, Recharts y d3-geo (dashboard)
- Jupyter / Google Colab, Git y GitHub

## Cómo ejecutar

### 1. Entorno de Python

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Datos

Los CSV grandes (~112 MB) no se suben a GitHub. Descargue el dataset oficial en
`data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv` y prepare los archivos con los scripts
de `src/data_processing/` (ver `docs/data/README_datos.md`). El resto de insumos y resultados
(población INEI, referencias, dataset de ML, modelos) ya están versionados.

### 3. Procesamiento distribuido y Machine Learning

```powershell
python -m src.distributed.main ejecutar --modo distribuido --workers 4   # MapReduce
python -m src.distributed.main ml --modo distribuido --workers 4         # ML distribuido
python -m pytest tests/ -v                                              # pruebas
```

Más detalles en `src/distributed/README.md`.

### 4. Dashboard (API + frontend)

```powershell
cd frontend; npm install; npm run build; cd ..        # compila el dashboard (una sola vez)
uvicorn src.api.main:app --port 8000                   # API + dashboard
```

Abra http://localhost:8000 (dashboard) o http://localhost:8000/docs (documentación de la API).
Para desarrollar el frontend con recarga automática: `uvicorn src.api.main:app --reload --port 8000`
en una terminal y `cd frontend; npm run dev` en otra (http://localhost:5173).

### 5. Despliegue (Docker + Render)

La imagen se define en `Dockerfile` (compila el frontend, instala solo `requirements-deploy.txt` y descarga
el dataset oficial verificando su SHA-256). Con Docker instalado: `docker build -t epidemia-data-ai .` y
`docker run -p 8000:8000 epidemia-data-ai`.

En Render: **New > Blueprint**, elegir este repositorio y la rama; `render.yaml` crea el servicio web.
El plan gratuito tiene 512 MB de RAM y 0,1 CPU, por lo que se fija `EPIDEMIA_MAX_WORKERS=1`: el
dashboard completo funciona, pero las ejecuciones en vivo son solo secuenciales (las distribuidas se
demuestran en local). El servicio se suspende tras 15 minutos sin visitas y tarda cerca de un minuto en
despertar.

El dashboard tiene cuatro secciones: **Panorama** (indicadores, evolución anual y semanal, ranking y
perfil demográfico), **Incidencia** (mapa del Perú por 100 000 habitantes, ranking y tendencias),
**Predicciones ML** (métricas, predicciones 2025 y 2026, simulador con el modelo en vivo) y
**Cómputo distribuido** (benchmarks y ejecución en vivo del MapReduce y del ML distribuido con
diagrama de Gantt por worker).

## Organización del equipo

| Integrante | Responsabilidad |
|---|---|
| 1 | Liderazgo, arquitectura e integración |
| 2 | Adquisición y limpieza de datos |
| 3 | Análisis estadístico y epidemiológico |
| 4 | Procesamiento paralelo y distribuido |
| 5 | Machine Learning y predicciones |
| 6 | Backend, frontend y dashboard |

## Estructura del proyecto

- `data/`: datos originales y procesados.
- `notebooks/`: notebooks de análisis.
- `src/data_processing/`: preparación de datos.
- `src/distributed/`: procesamiento paralelo y distribuido.
- `src/machine_learning/`: modelos predictivos.
- `src/api/`: backend.
- `frontend/`: interfaz web.
- `models/`: modelos entrenados.
- `docs/`: documentación.
- `tests/`: pruebas.

## Objetivo

Construir una plataforma que permita analizar tendencias epidemiológicas y consultar predicciones de casos de dengue por ubicación y periodo semanal.

## Consideraciones

Las predicciones son estimaciones generadas por un modelo estadístico y no constituyen diagnósticos médicos ni alertas epidemiológicas oficiales.
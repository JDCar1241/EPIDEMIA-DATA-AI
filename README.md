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

- Python
- Pandas y NumPy
- PySpark
- Multiprocessing
- LightGBM
- FastAPI
- React
- PostgreSQL
- Git y GitHub
- Google Colab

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
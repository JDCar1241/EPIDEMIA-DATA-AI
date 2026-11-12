# ORGANIZACIÓN DEL EQUIPO – EPIDEMIA DATA AI

## 1. Objetivo
Desarrollar una plataforma distribuida para analizar y predecir la incidencia de dengue en el Perú mediante procesamiento de datos, técnicas de Machine Learning y visualización de resultados.

## 2. Distribución de responsabilidades

| Integrante | Rama | Responsabilidad |
|---|---|---|
| 1 | integrante-1-coordinacion | Arquitectura, coordinación, GitHub e integración |
| 2 | integrante-2-datos | Descarga, exploración y limpieza del dataset |
| 3 | integrante-3-analisis | Análisis estadístico y epidemiológico |
| 4 | integrante-4-distribuido | MapReduce, PySpark y procesamiento distribuido |
| 5 | integrante-5-ml | Entrenamiento y evaluación del modelo predictivo |
| 6 | integrante-6-dashboard | API, dashboard e integración visual |

## 3. Estructura del repositorio

- `data/raw/`: datos originales, no se suben a GitHub.
- `data/processed/`: datos procesados, no se suben a GitHub.
- `data/reports/`: reportes de calidad y resultados.
- `docs/`: documentación del proyecto.
- `notebooks/`: notebooks de experimentación.
- `src/data_processing/`: limpieza y transformación.
- `src/distributed/`: procesamiento paralelo y distribuido.
- `src/machine_learning/`: modelos predictivos.
- `src/api/`: servicios backend.
- `frontend/`: interfaz y dashboard.
- `models/`: modelos entrenados, no se suben directamente a GitHub.
- `tests/`: pruebas del sistema.

## 4. Reglas de trabajo con GitHub

1. Cada integrante trabaja en su propia rama.
2. No se realizan cambios directamente en `main`.
3. Los cambios se suben mediante commits y `git push`.
4. Cada integrante crea un Pull Request hacia `main`.
5. El integrante 1 revisa e integra los cambios.
6. Antes de comenzar una tarea, actualizar la rama con los cambios necesarios de `main`.

## 5. Reglas para los datos

- Utilizar como fuente oficial el dataset de vigilancia epidemiológica del dengue de Datos Abiertos Perú.
- No subir archivos CSV grandes ni datos originales a GitHub.
- Documentar las columnas y tipos de datos encontrados.
- No eliminar registros sin justificar la decisión.
- Registrar las transformaciones aplicadas.
- Diferenciar los diagnósticos confirmados, probables y sospechosos.

## 6. Flujo general del proyecto

1. Obtener y examinar los datos.
2. Limpiar y transformar la información.
3. Realizar el análisis epidemiológico.
4. Implementar el procesamiento paralelo y distribuido.
5. Entrenar y evaluar el modelo predictivo.
6. Desarrollar la API y el dashboard.
7. Integrar, probar y documentar la plataforma.

## 7. Responsable de integración

El integrante 1 coordina las actividades, mantiene la estructura del repositorio, revisa los Pull Requests y verifica que los módulos funcionen correctamente en conjunto.
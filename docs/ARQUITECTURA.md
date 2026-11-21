# ARQUITECTURA DEL PROYECTO EPIDEMIA DATA AI

## 1. Descripción general

EPIDEMIA DATA AI es una plataforma de análisis y predicción de casos de dengue en el Perú mediante procesamiento de datos, computación distribuida y Machine Learning.

## 2. Arquitectura por módulos

### Módulo 1: Gestión y configuración
Responsable: Integrante 1.

- Organización del repositorio.
- Configuración general.
- Integración de módulos.
- Pruebas y documentación.

### Módulo 2: Procesamiento de datos
Responsable: Integrante 2.

- Descarga del dataset oficial.
- Inspección de columnas.
- Limpieza de datos.
- Preparación del dataset procesado.

### Módulo 3: Análisis epidemiológico
Responsable: Integrante 3.

- Análisis por departamento, provincia y distrito.
- Tendencias temporales.
- Distribución de casos.
- Indicadores epidemiológicos.

### Módulo 4: Computación distribuida
Responsable: Integrante 4.

- Procesamiento secuencial.
- Procesamiento paralelo.
- MapReduce.
- Distribución de tareas y datos.
- Comparación de tiempos de ejecución.

### Módulo 5: Machine Learning
Responsable: Integrante 5.

- Ingeniería de características.
- Entrenamiento de modelos.
- Predicción de casos.
- Evaluación del modelo.

### Módulo 6: Dashboard y API
Responsable: Integrante 6.

- API para consultar resultados.
- Panel de visualización.
- Filtros geográficos y temporales.
- Presentación de predicciones.

## 3. Flujo general de información

Dataset oficial
→ Inspección y limpieza
→ Análisis epidemiológico
→ Procesamiento distribuido
→ Entrenamiento y predicción
→ API
→ Dashboard.

## 4. Directorios principales

- data/raw: datos originales.
- data/processed: datos procesados.
- data/reports: informes y resultados.
- src/data_processing: procesamiento de datos.
- src/distributed: computación distribuida.
- src/machine_learning: modelos de Machine Learning.
- src/api: servicios API.
- frontend: interfaz visual.
- models: modelos entrenados.
- tests: pruebas automáticas.
- docs: documentación.

## 5. Consideraciones

Los módulos deben compartir los nombres de columnas, formatos de archivos y rutas acordadas en el contrato de datos.

La integración se realizará mediante GitHub y Pull Requests.
# Guía de procesamiento de datos

## Responsable
Integrante 2 – Datos.

## Objetivo
Preparar el dataset oficial de vigilancia epidemiológica del dengue para su análisis y procesamiento posterior.

## Fuente oficial
Datos Abiertos Perú – Vigilancia Epidemiológica de Dengue:
https://www.datosabiertos.gob.pe/dataset/vigilancia-epidemiol%C3%B3gica-de-dengue/resource/79e21c8d-3a94-4ac5-b234-bace71fe9675

## Procedimiento
1. Descargar el archivo CSV original.
2. Guardarlo en `data/raw/`.
3. Ejecutar `python src/data_processing/inspeccionar_dataset.py`.
4. Revisar las columnas, tipos de datos, nulos y duplicados.
5. Elaborar el diccionario de datos.
6. Proponer las reglas de limpieza sin modificar el original.
7. Generar el dataset procesado y el reporte de calidad.

## Entregables
- Dataset limpio.
- Diccionario de datos.
- Reporte de calidad.
- Script reproducible de limpieza.

## Restricciones
No subir archivos CSV al repositorio GitHub. No eliminar registros ni columnas sin documentar y justificar la decisión.
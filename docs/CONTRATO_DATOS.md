# CONTRATO DE DATOS – EPIDEMIA DATA AI

## 1. Fuente
Dataset oficial: Vigilancia Epidemiológica de Dengue – Datos Abiertos Perú.

## 2. Objetivo
Obtener, inspeccionar, limpiar y documentar los registros de dengue para su posterior análisis estadístico, procesamiento distribuido y entrenamiento de modelos predictivos.

## 3. Tareas del integrante 2
1. Descargar el CSV original.
2. Identificar todas las columnas existentes.
3. Registrar el número de filas y columnas.
4. Identificar valores nulos y duplicados.
5. Revisar tipos de datos y valores inconsistentes.
6. Analizar los registros por diagnóstico.
7. Limpiar los datos justificando cada transformación.
8. Guardar el dataset limpio en `data/processed/`.
9. Generar un reporte de calidad en `data/reports/`.
10. Documentar los cambios realizados.

## 4. Archivos esperados

- `data/raw/dengue_original.csv`
- `data/processed/dengue_limpio.csv`
- `data/reports/reporte_calidad_datos.md`
- `docs/DICCIONARIO_DATOS.md`

Los nombres podrán ajustarse si el archivo original tiene otro nombre.

## 5. Reglas importantes
- No modificar ni sobrescribir el CSV original.
- No eliminar columnas sin justificarlo.
- No eliminar registros sin documentar el motivo.
- No asumir que los valores nulos son errores.
- Conservar la información geográfica y temporal.
- Mantener diferenciados los diagnósticos confirmados, probables y sospechosos.
- No subir los CSV al repositorio GitHub.

## 6. Entrega
El integrante 2 debe entregar:
- Dataset limpio.
- Diccionario de datos.
- Reporte de calidad.
- Notebook o script reproducible de limpieza.
- Resumen de las transformaciones realizadas.
## 7. Compatibilidad e integración

- Los nombres de las columnas originales deben documentarse en el diccionario de datos.
- No renombrar columnas sin comunicarlo y documentarlo.
- El CSV limpio debe utilizar codificación UTF-8.
- Los campos de fecha, año y semana epidemiológica deben tener formatos consistentes.
- Los diagnósticos confirmados, probables y sospechosos deben mantenerse diferenciados.
- El archivo procesado debe poder leerse utilizando Pandas y PySpark.
- Registrar las transformaciones aplicadas y la cantidad de registros antes y después de la limpieza.
- No calcular tasas de incidencia sin contar con denominadores poblacionales oficiales.
# Resultados de prueba de procesamiento Spark

## Entorno
- Python: 3.12.10
- PySpark: 4.3.0
- Java: 21.0.13
- Modo: local[*]

## Dataset
- Fuente: Vigilancia Epidemiológica de Dengue.
- Periodo: 2000-2025.
- Registros procesados: 1,065,274.
- Columnas: 15.
- Departamentos: 23.

## Particionamiento
- Particiones utilizadas: 4.
- Operación: agrupación por departamento.
- Resultado: ejecución satisfactoria.

## Principales resultados
- Piura: 239,078.
- Lima: 124,514.
- Loreto: 113,186.
- La Libertad: 101,018.
- Ica: 69,132.

## Conclusión
Se verificó que PySpark puede cargar y procesar
el dataset real de dengue y realizar agrupaciones
por departamento utilizando cuatro particiones.

Esta prueba corresponde a procesamiento paralelo
local y no representa todavía un clúster multinodo.
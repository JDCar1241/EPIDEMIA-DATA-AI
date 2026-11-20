# Módulo del Integrante 4: procesamiento secuencial, paralelo y distribuido (MapReduce)

Misma operación MapReduce, mismo dataset y mismas 16 particiones en los tres modos:
agrupar por **año, departamento, semana, diagnóstico y UBIGEO** y contar `total_notificaciones`,
`casos_confirmados` (tipo_dx = C) y `casos_probables` (tipo_dx = P).

## 1. Preparación (Windows + VS Code, PowerShell)

```powershell
cd EPIDEMIA-DATA-AI
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Coloca el CSV (no se sube a GitHub) en `data\processed\dengue_limpio.csv`
(si no existe, se usa `data\raw\datos_abiertos_vigilancia_dengue_2000_2025_0.csv`).
Opcional: `data\analysis\referencia_procesamiento_distribuido.csv` (Integrante 3) para validar contra su referencia.

## 2. Ejecución paso a paso (desde la raíz del repo)

```powershell
python -m src.distributed.main particionamiento                      # análisis + gráfico de carga
python -m src.distributed.main ejecutar --modo secuencial
python -m src.distributed.main ejecutar --modo paralelo --workers 4
python -m src.distributed.main ejecutar --modo distribuido --workers 4
python -m pytest tests/test_equivalencia.py -v                        # pruebas de equivalencia
python -m src.distributed.main benchmark --repeticiones 5 --paralelo 2 4 --distribuido 2 4
python -m src.distributed.main informe                                # results\INFORME_INTEGRANTE_4.docx
```

Cada ejecución imprime `VALIDACIÓN: OK` solo si los totales son 1,065,274 / 955,112 / 110,162,
hay 433 filas año–departamento y no se pierden ni duplican particiones.

## 3. Distribución real entre computadoras (recomendado para la demostración)

En **cada** PC worker (mismo CSV local, misma red; abre el puerto en el firewall):

```powershell
python -m src.distributed.worker --host 0.0.0.0 --port 5001 --csv RUTA\dengue_limpio.csv --token CLAVE
```

En la PC Master:

```powershell
python -m src.distributed.main ejecutar --modo distribuido --remotos 192.168.1.10:5001 192.168.1.11:5001 --token CLAVE
python -m src.distributed.main benchmark --remotos 192.168.1.10:5001 192.168.1.11:5001 --token CLAVE
```

Sin `--remotos`, los workers se lanzan en `localhost` (procesos independientes con red propia,
pero **la misma máquina**: no son nodos físicos distintos; así debe decirse en la exposición).
Usa una red de confianza: no hay cifrado, solo token.

## 4. Opcional: PySpark

```powershell
pip install pyspark      # requiere Java 17 o 21
python -m src.distributed.pyspark_job --master local[4]
```

`local[N]` es paralelismo en una máquina; un clúster Spark real requiere `--master spark://IP:7077`.

## 5. Qué mide el benchmark

`t_lectura` (común, no entra al speedup) · `t_init` (arranque de procesos/workers; en distribuido incluye cargar el CSV en cada worker) ·
`t_proceso` (MAP + transferencia + REDUCE, mediana) · `t_total = t_init + t_proceso`.
Speedup = T_secuencial / T_modo; Eficiencia = Speedup / trabajadores. Salidas en `results/benchmarks/`
(`comparacion_rendimiento.csv/.json`, gráficos, `detalle_benchmark.json`) y `results/mapreduce/`.

## 6. Machine Learning distribuido (LightGBM sobre los mismos workers TCP)

Distribuye el procedimiento del notebook 06 (Integrante 5) sobre la arquitectura Master–Workers.
Usa `data/reports/dataset_ml_entrenamiento.csv` (versionado; no requiere el CSV grande).

| Fase | Qué se distribuye | Tipo de paralelismo |
|---|---|---|
| 1. Búsqueda de hiperparámetros | una configuración LightGBM por tarea (train 2000-2023, validación 2024, early stopping) | de tareas |
| 2. Modelo final | la mejor configuración se reentrena con 2000-2024 en un worker | — |
| 3. Difusión del modelo | el modelo (texto LightGBM, ~1.4 MB) se envía a todos los workers | broadcast |
| 4. Predicción 2025 | un bloque de distritos por tarea; el coordinador consolida | de datos |

```powershell
python -m src.distributed.main ml --modo secuencial                       # 5 configuraciones del notebook
python -m src.distributed.main ml --modo distribuido --workers 4
python -m src.distributed.main ml --modo distribuido --workers 4 --busqueda ampliada   # 25 configuraciones
python -m src.distributed.main ml-benchmark --repeticiones 3              # tabla + gráfico
python -m pytest tests/test_ml_distribuido.py -v
```

`VALIDACIÓN vs notebook 06: OK` significa que se eligió la misma configuración (63 hojas, lr 0.05,
207 iteraciones), MAE validación 2024 = 9.6664, MAE prueba 2025 = 3.3498 y las predicciones coinciden
con `data/reports/predicciones_dengue_2025.csv`. El modo secuencial y el distribuido producen
predicciones idénticas.

**Tolerancia a fallos:** `Coordinador.repartir` reencola la tarea de un worker caído y los workers
vivos siguen esperando mientras falten resultados (probado matando un worker en pleno entrenamiento:
`test_tolerancia_a_fallos_worker_muere_durante_entrenamiento`).

Salidas: `results/ml_distribuido/comparacion_rendimiento_ml.csv`, `grafico_tiempos_ml.png` y
`busqueda_<notebook|ampliada>/<modo>/` (búsqueda, predicciones, tareas por worker, resumen).

## Estructura

```
src/distributed/  config, data_io, partitioning, mapreduce (Mapper/Reducer), sequential, parallel,
                  protocol, worker, coordinator, distributed, validate, memoria, benchmark, make_report, pyspark_job, main,
                  ml_distribuido (funciones ML), ml_job (orquestación ML), ml_benchmark
tests/test_equivalencia.py, tests/test_ml_distribuido.py
results/{mapreduce,benchmarks,ml_distribuido}/   (los de rendimiento se generan en tu equipo)
```

# Documentaci?n de datos: EPIDEMIA DATA AI

## 1. Objetivo

Esta documentaci?n describe la fuente, los archivos, el flujo de preparaci?n, las validaciones y las limitaciones del dataset de vigilancia epidemiol?gica del dengue utilizado por EPIDEMIA DATA AI.

El trabajo de adquisici?n, exploraci?n, auditor?a y preparaci?n corresponde al Integrante 2.

## 2. Fuente oficial

- Entidad fuente: MINSA / CDC Per?.
- Plataforma: Plataforma Nacional de Datos Abiertos.
- Dataset: Vigilancia Epidemiol?gica de dengue.
- Periodo observado: 2000?2025.
- Recurso oficial: [Vigilancia epidemiol?gica de dengue](https://www.datosabiertos.gob.pe/dataset/vigilancia-epidemiol%C3%B3gica-de-dengue/resource/79e21c8d-3a94-4ac5-b234-bace71fe9675).

La fecha exacta de descarga no se consigna porque no se dispone de una evidencia verificable de esa fecha.

## 3. Archivos locales

Los archivos de datos se almacenan localmente y est?n excluidos de Git mediante `.gitignore`.

| Etapa | Archivo | Descripci?n |
|---|---|---|
| Original | `data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv` | Copia local del recurso descargado. No debe modificarse. |
| Geograf?a corregida | `data/processed/dengue_geografia_limpia.csv` | Resultado de correcciones controladas en provincia y distrito. |
| Dataset final | `data/processed/dengue_limpio.csv` | Archivo final normalizado y serializado en UTF-8 sin BOM. |
| Log geogr?fico | `data/reports/registro_correcciones_geograficas.csv` | Registro de transformaciones geogr?ficas. |
| Validaci?n geogr?fica | `data/reports/validacion_dataset_procesado.json` | Resultado de la comparaci?n entre el original y el archivo con correcciones geogr?ficas. |
| Resumen final | `data/reports/resumen_dataset_limpio.json` | Resumen de la generaci?n del dataset final. |
| Informe de calidad | `data/reports/reporte_calidad_datos.md` | Informe detallado de calidad, disponible localmente. |

Los archivos CSV, JSON y el informe local no deben agregarse al repositorio. Se versionan los scripts y la documentaci?n metodol?gica, no los datos descargados ni los reportes generados.

## 4. Caracter?sticas del dataset

- Filas: 1,065,274.
- Columnas: 15.
- Periodo: 2000?2025.
- Formato: CSV.
- Separador: coma.
- Codificaci?n del archivo original: UTF-8 con BOM.
- Codificaci?n del archivo final: UTF-8 sin BOM.
- Columnas de texto: 12.
- Columnas num?ricas enteras: 3.

El orden y los nombres de las columnas se conservan respecto de la fuente original. El detalle de cada variable se encuentra en `docs/DICCIONARIO_DATOS.md`.

## 5. Flujo de procesamiento

El proceso ejecutado consta de las siguientes etapas:

1. **Adquisici?n:** conservaci?n local del archivo original en `data/raw/`.
2. **Inspecci?n:** revisi?n de estructura, tipos, periodo, categor?as y valores nulos.
3. **Auditor?a:** an?lisis de duplicados, anomal?as de edad, c?digos geogr?ficos y valores de localidad.
4. **Correcci?n geogr?fica controlada:** aplicaci?n de equivalencias verificadas para provincia y distrito.
5. **Validaci?n geogr?fica:** comparaci?n por bloques para comprobar conservaci?n de filas, columnas y valores no autorizados.
6. **Generaci?n final:** lectura por bloques y escritura del dataset final en UTF-8 sin BOM.
7. **Validaci?n de lectura:** comprobaci?n de compatibilidad con Pandas y PySpark.

## 6. Scripts principales

| Script | Responsabilidad |
|---|---|
| `src/data_processing/inspeccionar_dataset.py` | Inspecci?n inicial de la fuente. |
| `src/data_processing/preparar_dataset.py` | Diagn?stico de estructura y calidad. |
| `src/data_processing/analisis_duplicados.py` | Auditor?a de duplicados exactos. |
| `src/data_processing/auditoria_anomalias.py` | Revisi?n de anomal?as identificadas. |
| `src/data_processing/limpiar_geografia_verificada.py` | Correcciones geogr?ficas controladas. |
| `src/data_processing/validar_dataset_procesado.py` | Validaci?n de integridad tras la correcci?n geogr?fica. |
| `src/data_processing/generar_dataset_limpio.py` | Generaci?n del archivo final por bloques. |

Los scripts de transformaci?n escriben archivos en `data/processed/` y `data/reports/`. Antes de repetir el proceso deben revisarse sus rutas de salida, respaldar los resultados existentes y comprobar las protecciones de sobrescritura. No ejecutar nuevamente sobre los resultados actuales como parte de una simple inspecci?n.

## 7. Notebooks

- `notebooks/exploracion/exploracion_dataset.ipynb`: inspecci?n del archivo original, estructura, nulos, categor?as, periodo y variables geogr?ficas.
- `notebooks/limpieza/limpieza_dataset.ipynb`: documentaci?n del flujo y validaci?n de los archivos procesados sin sobrescribirlos.

Para abrirlos desde VS Code, utilizar la extensi?n Jupyter y seleccionar el int?rprete del entorno virtual del proyecto.

Activaci?n del entorno en PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Apertura de Jupyter:

```powershell
jupyter notebook
```

## 8. Reglas de conservaci?n y limpieza

- El archivo original no se modifica.
- No se eliminan columnas sin autorizaci?n y justificaci?n.
- No se eliminan registros por el solo hecho de ser duplicados exactos.
- Los valores nulos no se consideran autom?ticamente errores.
- Se conservan las variables geogr?ficas y temporales.
- Se mantienen diferenciadas las categor?as de diagn?stico observadas.
- No se crea una categor?a de diagn?stico que no est? presente en la fuente.
- Los c?digos UBIGEO, DIRESA y LOCALCOD se manejan como texto.
- No se calculan tasas de incidencia sin denominadores poblacionales oficiales.
- Toda transformaci?n debe quedar documentada y ser reproducible.

## 9. Hallazgos principales de calidad

- `localcod`: 149,652 valores nulos.
- `localidad`: 123,635 valores nulos.
- `diresa`: 23 valores nulos.
- Se identificaron 95,078 grupos de duplicados exactos; su existencia no demuestra por s? sola que sean eventos inv?lidos.
- Se detectaron 12 registros con edad superior a 120 en la unidad identificada como a?os.
- Se identificaron 336 valores de localidad con el car?cter de reemplazo U+FFFD; se conservaron porque no se dispone de una correcci?n verificable.
- La variable `tipo_dx` presenta las categor?as observadas C y P. No se a?adi? una categor?a S.
- No existe un identificador ?nico de paciente o evento en las 15 columnas disponibles.

Las cifras y el an?lisis detallado est?n desarrollados en `docs/DICCIONARIO_DATOS.md`, los documentos de auditor?a de `docs/data/` y el informe local de calidad.

## 10. Validaci?n tecnol?gica

El archivo final fue le?do correctamente con:

- Pandas: 1,065,274 filas y 15 columnas.
- PySpark: 1,065,274 filas y 15 columnas.

El esquema utiliza tipos de texto para las variables categ?ricas y geogr?ficas, y tipos enteros para `ano`, `semana` y `edad`.

## 11. Limitaciones

- No se dispone de un identificador ?nico de paciente o evento.
- Los duplicados exactos requieren interpretaci?n epidemiol?gica antes de cualquier exclusi?n.
- Los valores nulos de localidad y c?digo local no se imputaron.
- Los caracteres U+FFFD en algunas localidades permanecen sin correcci?n.
- No se dispone de denominadores poblacionales oficiales dentro del archivo.
- La interpretaci?n sem?ntica de ciertos c?digos debe contrastarse con los metadatos oficiales de la fuente.

## 12. Entrega al equipo

El dataset final local se encuentra en:

`data/processed/dengue_limpio.csv`

Los integrantes que necesiten utilizarlo deben obtenerlo mediante el mecanismo de intercambio de datos acordado por el equipo. No deben esperar encontrar el CSV en GitHub, ya que est? excluido deliberadamente del repositorio.

Documentos complementarios:

- `docs/DICCIONARIO_DATOS.md`
- `docs/data/fuente_dataset.md`
- `docs/data/politica_limpieza.md`
- `docs/data/limpieza_geografica_controlada.md`
- `docs/data/informe_calidad_dataset.md`
- `data/reports/reporte_calidad_datos.md` (informe local, no versionado)

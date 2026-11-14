# Diccionario de datos: Vigilancia epidemiológica del dengue en Perú

## 1. Información general

| Característica | Descripción |
|---|---|
| Proyecto | EPIDEMIA DATA AI |
| Dataset | Vigilancia epidemiológica del dengue en Perú |
| Fuente | Plataforma Nacional de Datos Abiertos del Perú, MINSA / CDC Perú |
| Periodo cubierto | 2000-2025 |
| Archivo original | `data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv` |
| Archivo procesado | `data/processed/dengue_limpio.csv` |
| Total de registros | 1,065,274 |
| Total de columnas | 15 |
| Codificación del archivo procesado | UTF-8 sin BOM |
| Separador | Coma (`,`) |
| Formato | CSV |

Este diccionario describe los nombres, tipos, significados, ejemplos y observaciones de las columnas del dataset procesado.

Los nombres de las 15 columnas se conservaron respecto al archivo de origen. La limpieza geográfica controlada modificó determinados valores de provincia y distrito mediante equivalencias verificadas con el catálogo UBIGEO del INEI. No se eliminaron columnas ni registros.

## 2. Diccionario de columnas

Los ejemplos de esta tabla fueron extraídos directamente del archivo final mediante Pandas. Los valores categóricos enumerados corresponden a las categorías observadas durante la inspección.

| N.° | Nombre original | Nombre final | Tipo de dato | Descripción | Ejemplo real |
|---:|---|---|---|---|---|
| 1 | `departamento` | `departamento` | string | Departamento del Perú asociado al registro epidemiológico. | HUANUCO |
| 2 | `provincia` | `provincia` | string | Provincia correspondiente a la ubicación geográfica del registro. | LEONCIO PRADO |
| 3 | `distrito` | `distrito` | string | Distrito correspondiente a la ubicación geográfica del registro. | LUYANDO |
| 4 | `localidad` | `localidad` | string | Localidad consignada en el registro epidemiológico. Puede contener valores nulos. | SANTA ROSA DE SHAPAJILLLA |
| 5 | `enfermedad` | `enfermedad` | string | Clasificación descriptiva de la enfermedad según la presentación clínica del dengue. | DENGUE SIN SIGNOS DE ALARMA |
| 6 | `ano` | `ano` | int64 | Año correspondiente al registro epidemiológico. | 2000 |
| 7 | `semana` | `semana` | int64 | Semana epidemiológica correspondiente al registro. | 47 |
| 8 | `diagnostic` | `diagnostic` | string | Código de clasificación diagnóstica del dengue. | A97.0 |
| 9 | `tipo_dx` | `tipo_dx` | string | Código del tipo de diagnóstico registrado. | P |
| 10 | `diresa` | `diresa` | string | Código o identificación de la Dirección Regional de Salud asociada al registro. Puede contener valores nulos. | 10 |
| 11 | `ubigeo` | `ubigeo` | string | Código geográfico UBIGEO asociado a la ubicación del registro. Se conserva como texto para mantener su estructura. | 100605 |
| 12 | `localcod` | `localcod` | string | Código de localidad registrado en la fuente. Se conserva como texto porque puede contener valores alfanuméricos, ceros y nulos. | 0218010001 |
| 13 | `edad` | `edad` | int64 | Valor numérico de la edad registrada. Su unidad depende de `tipo_edad`. | 9 |
| 14 | `tipo_edad` | `tipo_edad` | string | Código que identifica la unidad de medida de la edad. | A |
| 15 | `sexo` | `sexo` | string | Código de sexo consignado en el registro. | M |

### 2.1. Valores y categorías observadas por columna

| Columna | Valores o ejemplos observados | Observaciones |
|---|---|---|
| `departamento` | HUANUCO, UCAYALI, JUNIN | Variable geográfica textual. |
| `provincia` | LEONCIO PRADO, CORONEL PORTILLO, CHANCHAMAYO | Algunos valores fueron corregidos mediante equivalencias verificadas. |
| `distrito` | LUYANDO, JOSE CRESPO Y CASTILLO, MARIANO DAMASO BERAUN | Algunos valores fueron corregidos mediante equivalencias verificadas. |
| `localidad` | SANTA ROSA DE SHAPAJILLLA, NARANJILLO, AUCAYACU | Presenta valores nulos y algunos caracteres de reemplazo Unicode. |
| `enfermedad` | DENGUE SIN SIGNOS DE ALARMA, DENGUE CON SIGNOS DE ALARMA, DENGUE GRAVE | Tres categorías identificadas. |
| `ano` | 2000, 2001, 2002 | Periodo general: 2000-2025. |
| `semana` | 47, 40, 48 | Valores observados entre 1 y 53. |
| `diagnostic` | A97.0, A97.1, A97.2 | Tres códigos diagnósticos identificados. |
| `tipo_dx` | C, P | No se identificó la categoría S. |
| `diresa` | 10, 25, 12 | Se conserva como texto; presenta 23 valores nulos. |
| `ubigeo` | 100605, 100604, 100606 | Los códigos no nulos tienen seis caracteres. |
| `localcod` | 0218010001, 0208010001, 0218030001 | Se conserva como texto por sus formatos heterogéneos. |
| `edad` | 9, 18, 32 | Su unidad depende de `tipo_edad`. |
| `tipo_edad` | A, M, D | Códigos observados. La interpretación de cada código debe contrastarse con los metadatos oficiales. |
| `sexo` | M, F | Códigos observados. La interpretación de cada código debe contrastarse con los metadatos oficiales. |

## 3. Valores y categorías identificadas

### 3.1. Enfermedad

Columna: `enfermedad`

| Valor | Descripción | Registros |
|---|---|---:|
| DENGUE SIN SIGNOS DE ALARMA | Dengue sin signos de alarma | 944,670 |
| DENGUE CON SIGNOS DE ALARMA | Dengue con signos de alarma | 116,407 |
| DENGUE GRAVE | Dengue grave | 4,197 |
| **Total** | | **1,065,274** |

### 3.2. Código diagnóstico

Columna: `diagnostic`

| Código | Descripción asociada | Registros |
|---|---|---:|
| A97.0 | Dengue sin signos de alarma | 944,670 |
| A97.1 | Dengue con signos de alarma | 116,407 |
| A97.2 | Dengue grave | 4,197 |
| **Total** | | **1,065,274** |

### 3.3. Tipo de diagnóstico

Columna: `tipo_dx`

| Código | Interpretación registrada en el análisis | Registros |
|---|---|---:|
| C | Confirmado | 955,112 |
| P | Probable | 110,162 |
| **Total** | | **1,065,274** |

El dataset inspeccionado contiene las categorías `C` y `P`. No se identificó una categoría `S`, por lo que no se agrega ni se presupone una clasificación de sospechoso.

### 3.4. Unidad de edad

Columna: `tipo_edad`

| Código | Interpretación por verificar | Registros |
|---|---|---:|
| A | Años | 1,058,299 |
| M | Meses | 6,644 |
| D | Días | 331 |
| **Total** | | **1,065,274** |

La interpretación de estos códigos debe confirmarse con los metadatos oficiales de la fuente. La edad debe analizarse conjuntamente con `tipo_edad`; no se debe asumir que todos los valores de `edad` están expresados en años.

### 3.5. Sexo

Columna: `sexo`

| Código | Interpretación por verificar | Registros |
|---|---|---:|
| F | Femenino | 572,211 |
| M | Masculino | 493,063 |
| **Total** | | **1,065,274** |

Los códigos observados se conservan sin transformación. Sus descripciones deben contrastarse con la documentación oficial de la fuente.

## 4. Observaciones sobre calidad y estructura

### 4.1. Valores nulos

El dataset procesado conserva los valores nulos identificados durante la inspección.

| Columna | Cantidad de nulos |
|---|---:|
| `localidad` | 123,635 |
| `diresa` | 23 |
| `localcod` | 149,652 |

Los valores nulos no fueron imputados ni eliminados, debido a que su ausencia no demuestra por sí misma que el registro sea inválido.

### 4.2. Variables geográficas

- `departamento`, `provincia` y `distrito` se conservan como texto.
- `ubigeo` se conserva como texto y sus valores no nulos tienen seis caracteres.
- `localcod` se conserva como texto porque presenta códigos alfanuméricos, ceros y valores nulos.
- Las correcciones de provincia y distrito se realizaron únicamente cuando existía una equivalencia geográfica verificada.
- Los problemas no resueltos de la columna `localidad` se conservaron para evitar modificaciones no justificadas.

### 4.3. Variables temporales

- `ano` representa el año del registro.
- `semana` representa la semana epidemiológica.
- El dataset contiene semanas entre 1 y 53.
- Los registros de semana 53 se conservaron; no se realizó una conversión automática del calendario epidemiológico.

### 4.4. Variables epidemiológicas

- `enfermedad` contiene la descripción clínica.
- `diagnostic` contiene el código diagnóstico.
- `tipo_dx` contiene los códigos de tipo de diagnóstico identificados en la fuente.
- Estas columnas no deben confundirse ni combinarse como si representaran una única variable.

### 4.5. Edad

Se identificaron 12 registros con `tipo_edad = A` y valores de `edad` superiores a 120. Estos registros fueron documentados como anomalías para revisión, pero no se eliminaron ni modificaron automáticamente.

## 5. Tipos de datos para procesamiento

Los tipos utilizados en la lectura del archivo procesado son:

| Tipo | Cantidad | Columnas |
|---|---:|---|
| string | 12 | `departamento`, `provincia`, `distrito`, `localidad`, `enfermedad`, `diagnostic`, `tipo_dx`, `diresa`, `ubigeo`, `localcod`, `tipo_edad`, `sexo` |
| int64 | 3 | `ano`, `semana`, `edad` |

En PySpark, las columnas de texto se leen como `StringType` y las numéricas como `LongType`.

Esta estructura permite conservar los códigos geográficos y epidemiológicos como texto y utilizar las variables numéricas en operaciones estadísticas.

## 6. Consideraciones para el análisis

1. No interpretar los registros como identificadores únicos de pacientes, debido a que la fuente no proporciona un identificador individual que permita confirmar esa condición.
2. No eliminar duplicados exactos automáticamente. Su existencia requiere evaluación epidemiológica y no demuestra por sí sola que sean registros inválidos.
3. No reemplazar valores nulos sin una justificación documentada.
4. No calcular tasas de incidencia sin contar con denominadores poblacionales oficiales correspondientes.
5. Mantener diferenciadas las categorías de diagnóstico disponibles.
6. Conservar las variables geográficas y temporales para los análisis posteriores.
7. Consultar la documentación de calidad antes de aplicar nuevas transformaciones.
8. Verificar las interpretaciones de los códigos categóricos con los metadatos oficiales antes de utilizarlos como etiquetas en análisis posteriores.

## 7. Archivos relacionados

| Archivo | Propósito |
|---|---|
| `data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv` | Fuente original preservada. |
| `data/processed/dengue_geografia_limpia.csv` | Dataset con correcciones geográficas verificadas. |
| `data/processed/dengue_limpio.csv` | Dataset final preparado para análisis. |
| `data/reports/resumen_dataset_limpio.json` | Resumen técnico de la generación del dataset. |
| `docs/data/fuente_dataset.md` | Documentación de la fuente. |
| `docs/data/politica_limpieza.md` | Criterios y restricciones de limpieza. |
| `docs/data/informe_calidad_dataset.md` | Informe de calidad y hallazgos. |
| `docs/data/limpieza_geografica_controlada.md` | Registro de correcciones geográficas. |

---

**Responsable:** Integrante 2 - Adquisición, inspección, limpieza y preparación de datos.

**Proyecto:** EPIDEMIA DATA AI.

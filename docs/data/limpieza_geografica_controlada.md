# Limpieza geográfica controlada del dataset de dengue

## 1. Objetivo

Realizar una limpieza controlada de las inconsistencias geográficas identificadas en el dataset de vigilancia epidemiológica del dengue del Perú, utilizando equivalencias contrastadas con el catálogo oficial del Instituto Nacional de Estadística e Informática (INEI).

El procedimiento busca corregir nombres de provincias y distritos afectados por el carácter de reemplazo Unicode (`�`), manteniendo la integridad, trazabilidad y estructura del conjunto de datos original.

## 2. Fuente de información

**Dataset:** Vigilancia epidemiológica de dengue 2000-2025.

**Fuente:** Plataforma Nacional de Datos Abiertos del Perú, información publicada por el sector salud.

**Catálogo geográfico de referencia:** INEI, Sistema de Consulta de Códigos Estandarizados, específicamente la clasificación UBIGEO.

Las equivalencias se verificaron considerando los códigos UBIGEO y la correspondencia jerárquica entre departamento, provincia y distrito.

## 3. Diagnóstico inicial

El análisis previo identificó caracteres de reemplazo Unicode (`�`) en tres columnas geográficas:

| Columna | Registros afectados |
|---|---:|
| Provincia | 17,142 |
| Distrito | 30,316 |
| Localidad | 336 |

Los valores dañados de provincia y distrito pudieron contrastarse con el catálogo oficial del INEI.

Las localidades requieren una revisión independiente, debido a que contienen nombres de centros poblados, asentamientos, direcciones y otras denominaciones que no necesariamente aparecen en el catálogo UBIGEO.

## 4. Equivalencias provinciales verificadas

Se validaron cuatro equivalencias provinciales:

| Departamento | Nombre original | Nombre oficial | Código provincial | Registros |
|---|---|---|---|---:|
| LAMBAYEQUE | FERRE�AFE | FERREÑAFE | 1402 | 6,479 |
| LIMA | CA�ETE | CAÑETE | 1505 | 5,976 |
| LORETO | DATEM DEL MARA�ON | DATEM DEL MARAÑÓN | 1607 | 4,592 |
| HUANUCO | MARA�ON | MARAÑÓN | 1007 | 95 |
| **Total** | | | | **17,142** |

## 5. Equivalencias distritales verificadas

Se validaron doce equivalencias distritales:

| UBIGEO | Departamento | Provincia | Nombre original | Nombre oficial | Registros |
|---|---|---|---|---|---:|
| 200701 | PIURA | TALARA | PARI�AS | PARIÑAS | 17,969 |
| 110102 | ICA | ICA | LA TINGUI�A | LA TINGUIÑA | 3,924 |
| 140115 | LAMBAYEQUE | CHICLAYO | SA�A | SAÑA | 861 |
| 170301 | MADRE DE DIOS | TAHUAMANU | I�APARI | IÑAPARI | 564 |
| 150105 | LIMA | LIMA | BRE�A | BREÑA | 378 |
| 220505 | SAN MARTIN | LAMAS | CU�UMBUQUI | CUÑUMBUQUI | 110 |
| 140201 | LAMBAYEQUE | FERRE�AFE | FERRE�AFE | FERREÑAFE | 3,942 |
| 140202 | LAMBAYEQUE | FERRE�AFE | CA�ARIS | CAÑARIS | 1 |
| 150501 | LIMA | CA�ETE | SAN VICENTE DE CA�ETE | SAN VICENTE DE CAÑETE | 498 |
| 150516 | LIMA | CA�ETE | ZU�IGA | ZÚÑIGA | 2 |
| 021806 | ANCASH | SANTA | NEPE�A | NEPEÑA | 2,044 |
| 081106 | CUSCO | PAUCARTAMBO | KOS�IPATA | KOSÑIPATA | 23 |
| **Total** | | | | | **30,316** |

## 6. Procedimiento de limpieza

Se implementó el script `src/data_processing/limpiar_geografia_verificada.py`.

El procedimiento realiza las siguientes operaciones:

1. Carga el dataset original sin modificarlo.
2. Conserva `ubigeo` como texto para evitar perder ceros iniciales.
3. Identifica registros mediante departamento, provincia, distrito y UBIGEO.
4. Comprueba que las cantidades coincidan con los valores esperados.
5. Aplica exclusivamente las equivalencias verificadas.
6. Registra cada transformación en un archivo de auditoría.
7. Comprueba que no se eliminen filas ni columnas.
8. Conserva intacta la columna `localidad`.
9. Exporta el dataset procesado y el registro de transformaciones.

Las condiciones de corrección se calculan sobre los valores originales para evitar interferencias entre las modificaciones provinciales y distritales.

## 7. Resultados de la limpieza

| Indicador | Resultado |
|---|---:|
| Registros originales | 1,065,274 |
| Registros procesados | 1,065,274 |
| Columnas originales | 15 |
| Columnas procesadas | 15 |
| Correcciones provinciales | 17,142 |
| Correcciones distritales | 30,316 |
| Filas únicas afectadas | 43,015 |
| Transformaciones registradas | 47,458 |
| Filas eliminadas | 0 |
| Columnas eliminadas | 0 |

Las 47,458 transformaciones corresponden a modificaciones de campos geográficos. Una misma fila puede contener una corrección provincial y otra distrital. Por ello, el total de filas únicas afectadas es 43,015.

## 8. Verificación independiente

Se realizó una comprobación independiente comparando el dataset original, el procesado y el registro de transformaciones.

| Verificación | Resultado |
|---|---|
| Existencia de los tres archivos | Correcto |
| Conservación de las 1,065,274 filas | Correcto |
| Conservación de las 15 columnas | Correcto |
| Mismo orden de columnas | Correcto |
| Columna `localidad` sin modificaciones | Correcto |
| Resto de columnas sin modificaciones | Correcto |
| Registro con 47,458 transformaciones | Correcto |
| Registro con 43,015 filas únicas | Correcto |

### Comparación de caracteres dañados

| Columna | Antes | Después |
|---|---:|---:|
| Provincia | 17,142 | 0 |
| Distrito | 30,316 | 0 |
| Localidad | 336 | 336 |

La comprobación confirmó que los caracteres dañados desaparecieron de las provincias y distritos corregidos, mientras que las localidades permanecieron intactas.

## 9. Localidades pendientes de revisión

Se conservaron los 336 registros de localidad que contienen el carácter de reemplazo Unicode (`�`).

No se aplicaron sustituciones automáticas porque estos valores requieren una validación específica mediante fuentes geográficas adicionales.

Esta decisión evita introducir nombres incorrectos o alterar denominaciones locales, direcciones y centros poblados.

## 10. Archivos generados

| Archivo | Descripción |
|---|---|
| `src/data_processing/limpiar_geografia_verificada.py` | Script de limpieza controlada |
| `data/processed/dengue_geografia_limpia.csv` | Dataset procesado |
| `data/reports/registro_correcciones_geograficas.csv` | Registro detallado de transformaciones |
| `docs/data/limpieza_geografica_controlada.md` | Documentación del procedimiento |

Los archivos CSV generados permanecen en directorios excluidos del control de versiones mediante `.gitignore`.

## 11. Conclusión

La limpieza geográfica controlada permitió corregir las inconsistencias verificadas en cuatro provincias y doce distritos, utilizando el catálogo oficial del INEI como referencia.

El procedimiento conservó la totalidad de los registros y las columnas originales, mantuvo intacta la información de localidades y generó un registro de auditoría para garantizar la trazabilidad de las modificaciones.

Las localidades que todavía presentan caracteres dañados quedan pendientes de una validación específica antes de cualquier intervención.

El dataset resultante queda disponible para las siguientes etapas de preparación y análisis de datos del proyecto EPIDEMIA-DATA-AI.
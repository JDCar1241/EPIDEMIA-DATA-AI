# Análisis y validación de nombres geográficos con caracteres dañados

## 1. Objetivo

Identificar registros cuyos nombres geográficos contienen el carácter de reemplazo Unicode `�`, analizar su relación con los códigos UBIGEO y contrastar las denominaciones afectadas con el catálogo oficial del Instituto Nacional de Estadística e Informática (INEI).

El objetivo es establecer equivalencias geográficas verificadas para una posterior limpieza controlada, conservando intacto el dataset original.

## 2. Resultados generales de la auditoría

Se identificaron los siguientes registros afectados:

| Campo | Registros afectados |
|---|---:|
| Provincia | 17,142 |
| Distrito | 30,316 |
| Localidad | 336 |

Los conteos corresponden a auditorías independientes por columna. No deben sumarse directamente porque una misma fila puede presentar caracteres dañados en más de un campo.

## 3. Validación oficial de provincias

Se contrastaron los nombres provinciales afectados con el catálogo del INEI.

| Departamento | Nombre original | Nombre oficial | Código provincial | Registros |
|---|---|---|---|---:|
| LAMBAYEQUE | FERRE�AFE | FERREÑAFE | 1402 | 6,479 |
| LIMA | CA�ETE | CAÑETE | 1505 | 5,976 |
| LORETO | DATEM DEL MARA�ON | DATEM DEL MARAÑÓN | 1607 | 4,592 |
| HUANUCO | MARA�ON | MARAÑÓN | 1007 | 95 |

**Resultado:** las cuatro equivalencias provinciales fueron contrastadas con la referencia oficial del INEI.

## 4. Validación oficial de distritos

Se verificaron los nombres y códigos UBIGEO de los doce distritos afectados.

| Departamento | Provincia | Nombre original | Nombre oficial | UBIGEO | Registros |
|---|---|---|---|---|---:|
| PIURA | TALARA | PARI�AS | PARIÑAS | 200701 | 17,969 |
| ICA | ICA | LA TINGUI�A | LA TINGUIÑA | 110102 | 3,924 |
| LAMBAYEQUE | CHICLAYO | SA�A | SAÑA | 140115 | 861 |
| MADRE DE DIOS | TAHUAMANU | I�APARI | IÑAPARI | 170301 | 564 |
| LIMA | LIMA | BRE�A | BREÑA | 150105 | 378 |
| SAN MARTIN | LAMAS | CU�UMBUQUI | CUÑUMBUQUI | 220505 | 110 |
| LAMBAYEQUE | FERRE�AFE | FERRE�AFE | FERREÑAFE | 140201 | 3,942 |
| LAMBAYEQUE | FERRE�AFE | CA�ARIS | CAÑARIS | 140202 | 1 |
| LIMA | CA�ETE | SAN VICENTE DE CA�ETE | SAN VICENTE DE CAÑETE | 150501 | 498 |
| LIMA | CA�ETE | ZU�IGA | ZÚÑIGA | 150516 | 2 |
| ANCASH | SANTA | NEPE�A | NEPEÑA | 021806 | 2,044 |
| CUSCO | PAUCARTAMBO | KOS�IPATA | KOSÑIPATA | 081106 | 23 |

**Resultado:** los doce nombres fueron contrastados con el catálogo del INEI y sus códigos UBIGEO.

## 5. Validación de equivalencias mediante Python

Se implementó el script:

`src/data_processing/validar_correcciones_geograficas.py`

El programa realiza las siguientes operaciones:

1. Carga el dataset original sin modificarlo.
2. Mantiene el campo UBIGEO como texto.
3. Compara los nombres geográficos utilizando el código UBIGEO y la jerarquía correspondiente.
4. Evalúa las equivalencias de distritos y provincias.
5. Calcula los registros asociados a cada equivalencia.
6. Calcula las filas únicas afectadas para evitar el doble conteo.
7. Genera un reporte CSV con los resultados.

### Resultados de ejecución

| Indicador | Resultado |
|---|---:|
| Equivalencias evaluadas | 16 |
| Equivalencias encontradas | 16 |
| Sin coincidencias | 0 |
| Registros asociados a distritos | 30,316 |
| Registros asociados a provincias | 17,142 |
| Filas únicas afectadas | 43,015 |

La suma de los registros asociados por nivel es 47,458. Sin embargo, 4,443 filas presentan simultáneamente una provincia y un distrito con nombres dañados.

Por tanto, el total de filas únicas afectadas por las equivalencias verificadas es de 43,015.

### Reporte generado

`data/reports/correcciones_geograficas_verificadas.csv`

El reporte contiene el nivel geográfico, código, departamento, nombre original, nombre oficial, cantidad de registros y estado de validación.

## 6. Tratamiento de localidades

Se identificaron 336 registros con caracteres dañados en el campo `localidad`.

A diferencia de provincias y distritos, las localidades pueden representar centros poblados, asentamientos, barrios, direcciones u otras denominaciones.

Por ese motivo:

- No se aplican reemplazos masivos.
- No se infieren nombres únicamente por similitud textual.
- Se requiere validación individual o mediante una fuente oficial adecuada.
- Se mantienen pendientes de revisión.

## 7. Decisiones de limpieza

1. Conservar el dataset original sin modificaciones.
2. Mantener UBIGEO como texto para preservar los ceros iniciales.
3. Utilizar el catálogo del INEI como referencia para las equivalencias geográficas verificadas.
4. Registrar las transformaciones en una tabla de equivalencias.
5. No eliminar registros por presentar caracteres dañados.
6. No modificar automáticamente las localidades pendientes.
7. Mantener trazabilidad entre los valores originales y los nombres oficiales.
8. Generar un dataset procesado independiente del archivo original.

## 8. Limitaciones

La validación realizada cubre las cuatro provincias y los doce distritos identificados en esta auditoría.

Las 336 localidades afectadas todavía requieren revisión.

Los resultados tampoco demuestran que todos los demás nombres geográficos del dataset estén libres de errores.

## 9. Reportes generados

- `validacion_ubigeo_geografia_danada.csv`
- `validacion_provincias_danadas.csv`
- `inventario_provincias_danadas.csv`
- `inventario_distritos_danados.csv`
- `inventario_localidades_danadas.csv`
- `correcciones_geograficas_verificadas.csv`

## 10. Conclusión

Se identificaron y validaron 16 equivalencias geográficas mediante códigos UBIGEO y contraste con el catálogo oficial del INEI: doce correspondientes a distritos y cuatro a provincias.

Las equivalencias están presentes en el dataset y afectan a 43,015 filas únicas.

Las localidades con caracteres dañados permanecen pendientes de revisión.

La validación se realizó sin modificar ni eliminar registros del dataset original. Las equivalencias obtenidas constituyen la base documentada para implementar una limpieza geográfica controlada y reproducible.
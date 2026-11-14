
# Análisis de calidad de la variable DIRESA

## 1. Objetivo

Evaluar la calidad de la variable `diresa` del dataset de vigilancia epidemiológica del dengue, identificando valores nulos, formatos y posibles inconsistencias en su correspondencia con el departamento.

## 2. Resultados generales

- Registros analizados: 1,065,274.
- Códigos DIRESA diferentes: 32.
- Valores nulos: 23.
- Registros con código de dos caracteres: 1,065,251.
- Registros con código nulo: 23.

La variable debe conservarse como texto para mantener formatos como `02`, `04` y `08`.

## 3. Análisis de valores nulos

Se identificaron 23 registros sin código DIRESA:

| Departamento | Provincia | Distrito | Registros |
|---|---|---|---:|
| UCAYALI | PADRE ABAD | BOQUERON | 22 |
| UCAYALI | PADRE ABAD | HUIPOCA | 1 |
| **Total** | | | **23** |

Los registros conservan información geográfica, incluyendo departamento, provincia, distrito y UBIGEO.

## 4. Correspondencia DIRESA - departamento

Se identificaron cuatro códigos asociados a más de un departamento:

- Código 11: ICA y UCAYALI.
- Código 13: LA LIBERTAD y TUMBES.
- Código 14: ocho departamentos.
- Código 36: AMAZONAS y LORETO.

También se encontraron departamentos asociados a varios códigos DIRESA.

Estas relaciones requieren validación con documentación oficial, considerando posibles cambios históricos en la organización sanitaria.

## 5. Análisis de combinaciones minoritarias

Se identificaron 55 registros en combinaciones minoritarias:

### Código 14 durante 2005

| Departamento | Registros |
|---|---:|
| AMAZONAS | 16 |
| CAJAMARCA | 24 |
| LA LIBERTAD | 1 |
| LIMA | 1 |
| PIURA | 2 |
| SAN MARTIN | 5 |
| TUMBES | 3 |
| **Total** | **52** |

Estos registros están distribuidos en distintos UBIGEO y requieren contrastarse con la codificación histórica de DIRESA.

### Casos aislados

| Código | Departamento | Año | UBIGEO | Registros |
|---|---|---:|---|---:|
| 11 | UCAYALI | 2012 | 250105 | 1 |
| 13 | TUMBES | 2015 | 240101 | 1 |
| 36 | LORETO | 2013 | 160201 | 1 |

También requieren validación.

## 6. Decisiones de preparación

| Situación | Decisión |
|---|---|
| Códigos válidos en formato de dos caracteres | Conservar como texto |
| Valores nulos | Mantener como nulos |
| Combinaciones minoritarias | Marcar para revisión |
| Códigos asociados a varios departamentos | Investigar con fuentes oficiales |
| Códigos poco frecuentes | Conservar provisionalmente |
| Registros sospechosos | No eliminar ni modificar automáticamente |

## 7. Reportes generados

- `auditoria_diresa.csv`
- `mapeo_diresa_departamento.csv`
- `inconsistencias_diresa_detalle.csv`

Ubicación: `data/reports/`.

## 8. Conclusión

La variable DIRESA presenta 23 valores nulos y algunas combinaciones que no mantienen una correspondencia única con el departamento.

La mayor concentración de combinaciones minoritarias corresponde al código 14 durante 2005, con 52 registros.

No se realizaron modificaciones sobre el dataset original. Los valores nulos y las combinaciones sospechosas se conservarán hasta disponer de documentación oficial que permita validar su significado y determinar si corresponde realizar alguna corrección.


# Análisis de nombres geográficos con caracteres dañados

## 1. Objetivo

Identificar y evaluar registros cuyos nombres geográficos contienen el carácter de reemplazo Unicode `�`, verificando su relación con los códigos UBIGEO.

## 2. Resultados generales

Se identificaron los siguientes registros afectados:

| Campo | Registros afectados |
|---|---:|
| Provincia | 17,142 |
| Distrito | 30,316 |
| Localidad | 336 |

Los resultados corresponden a auditorías independientes por columna. No deben sumarse, porque un mismo registro puede tener más de un campo afectado.

## 3. Provincias afectadas

| Departamento | Nombre registrado | Nombre candidato | Código provincial | Registros |
|---|---|---|---|---:|
| LAMBAYEQUE | FERRE�AFE | FERREÑAFE | 1402 | 6,479 |
| LIMA | CA�ETE | CAÑETE | 1505 | 5,976 |
| LORETO | DATEM DEL MARA�ON | DATEM DEL MARAÑÓN | 1607 | 4,592 |
| HUANUCO | MARA�ON | MARAÑÓN | 1007 | 95 |

Los nombres candidatos son hipótesis pendientes de contrastación con una fuente geográfica oficial.

## 4. Validación de UBIGEO

Se analizaron los 30,316 registros con nombres de distrito afectados.

Resultados:

- 12 códigos UBIGEO distintos.
- Todos tienen seis caracteres.
- Ningún código aparece asociado a varios departamentos.
- Ningún código aparece asociado a varias provincias.
- Ningún código aparece asociado a varios nombres de distrito.

No se encontraron inconsistencias internas.

## 5. Decisiones de tratamiento

1. Conservar los registros originales.
2. No reemplazar automáticamente los caracteres dañados.
3. Mantener UBIGEO como texto.
4. Contrastar los nombres con el catálogo oficial de UBIGEO del INEI.
5. Mantener las localidades pendientes de revisión individual.
6. Registrar las correcciones futuras en una tabla de equivalencias.

## 6. Limitaciones

La consistencia interna de los códigos UBIGEO no demuestra por sí sola que los nombres geográficos estén correctamente escritos.

La validación definitiva requiere una fuente oficial externa.

## 7. Reportes generados

- `validacion_ubigeo_geografia_danada.csv`
- `validacion_provincias_danadas.csv`
- `inventario_provincias_danadas.csv`
- `inventario_distritos_danados.csv`
- `inventario_localidades_danadas.csv`

## 8. Conclusión

Se identificaron nombres geográficos afectados por pérdida o corrupción de caracteres. Los códigos UBIGEO examinados presentan consistencia interna, por lo que constituyen una referencia útil para la validación posterior.

No se realizaron modificaciones ni eliminaciones en el dataset original.

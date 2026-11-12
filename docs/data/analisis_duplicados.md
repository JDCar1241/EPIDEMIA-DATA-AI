# Análisis de duplicados del dataset de dengue

## 1. Objetivo

Identificar registros exactamente repetidos en el dataset de vigilancia epidemiológica del dengue correspondiente al periodo 2000–2025.

## 2. Metodología

Se utilizó Python y Pandas para comparar las 15 columnas del dataset original. Se identificaron los grupos de filas que presentan coincidencias exactas en todos sus campos.

Se calcularon:
- Cantidad de grupos duplicados.
- Filas pertenecientes a grupos duplicados.
- Copias adicionales.
- Frecuencia de repetición.
- Distribución anual de las copias adicionales.

## 3. Resultados generales

| Indicador | Resultado |
|---|---:|
| Registros originales | 1,065,274 |
| Grupos duplicados | 95,078 |
| Filas involucradas en grupos | 244,511 |
| Copias adicionales | 149,433 |
| Máximo de repeticiones | 27 |
| Porcentaje global de copias adicionales | 14.03 % |

## 4. Hallazgos relevantes

Los años con mayor concentración de copias adicionales fueron:

- 2011: 11,004 copias adicionales, equivalentes al 39.18 % de sus registros.
- 2023: 35,809 copias adicionales, equivalentes al 13.95 %.
- 2024: 57,827 copias adicionales, equivalentes al 21.30 %.

El año 2011 presenta el mayor porcentaje, mientras que 2024 presenta la mayor cantidad absoluta.

## 5. Limitaciones

El dataset no contiene un identificador único de paciente o caso. Por esta razón, dos registros idénticos en las 15 columnas no necesariamente representan un mismo caso duplicado. Podrían corresponder a personas diferentes con características coincidentes.

## 6. Decisión de calidad

No se eliminarán automáticamente los registros duplicados durante esta etapa.

Se conservará el dataset original y se documentará la presencia de posibles duplicados para su posterior evaluación, considerando la documentación oficial de la fuente y la granularidad de los registros.

## 7. Archivos de evidencia

- `data/reports/impacto_duplicados_por_anio.csv`
- `data/reports/distribucion_duplicados.csv`
- `data/reports/grupos_duplicados_frecuentes.csv`

**Estado:** análisis exploratorio completado. Decisión de deduplicación pendiente de validación.
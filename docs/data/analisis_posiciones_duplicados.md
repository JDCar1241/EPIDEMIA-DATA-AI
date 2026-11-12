
# AuditorÃ­a de posiciones y proximidad de duplicados

## 1. Objetivo

Analizar la distribuciÃ³n fÃ­sica de los registros duplicados exactos dentro del dataset original de vigilancia epidemiolÃ³gica del dengue de PerÃº, identificando sus posiciones, distancias entre apariciones y patrones de proximidad.

El propÃ³sito es determinar si los registros duplicados se encuentran agrupados en posiciones consecutivas o distribuidos a lo largo del archivo.

Esta auditorÃ­a es exclusivamente diagnÃ³stica. No elimina, modifica ni corrige registros.

## 2. Fuente de datos

- Archivo: `datos_abiertos_vigilancia_dengue_2000_2025_0.csv`
- Periodo: 2000-2025.
- Registros originales: 1,065,274.
- Columnas: 15.
- Criterio de duplicidad: coincidencia exacta en las 15 columnas.

Se considera duplicado exacto un registro cuyos valores coinciden completamente con los de otro registro en todas las columnas del dataset.

## 3. MetodologÃ­a

Se desarrollÃ³ el script:

`src/data_processing/auditar_posiciones_duplicados.py`

El procedimiento comprende:

1. Cargar el dataset original sin modificar sus valores.
2. Asignar una posiciÃ³n correlativa a cada registro de datos, comenzando desde 1.
3. Identificar todos los registros que pertenecen a grupos de duplicados exactos.
4. Agrupar los registros utilizando las 15 columnas originales.
5. Ordenar las apariciones de cada grupo segÃºn su posiciÃ³n en el archivo.
6. Calcular la distancia entre apariciones consecutivas de un mismo grupo.
7. Calcular estadÃ­sticas de proximidad y separaciÃ³n.
8. Exportar los resultados para su revisiÃ³n.

### 3.1. DefiniciÃ³n de distancia

La distancia entre dos apariciones consecutivas de un mismo grupo se calcula mediante:

`distancia_filas = fila_actual - fila_anterior`

InterpretaciÃ³n:

- Distancia 1: apariciones en filas consecutivas.
- Distancia entre 2 y 10: apariciones cercanas.
- Distancia mayor que 10: apariciones separadas por mÃ¡s de diez filas.

La distancia total de un grupo corresponde a la diferencia entre su Ãºltima y primera apariciÃ³n.

## 4. Resultados generales

| Indicador | Resultado |
|---|---:|
| Registros originales | 1,065,274 |
| Filas pertenecientes a grupos duplicados | 244,511 |
| Grupos de duplicados exactos | 95,078 |
| Pares de apariciones analizados | 149,433 |
| Pares consecutivos | 1,620 |
| Pares separados entre 2 y 10 filas | 6,841 |
| Pares separados por mÃ¡s de 10 filas | 140,972 |

Los 149,433 pares analizados corresponden a las distancias entre apariciones consecutivas de cada grupo, no al nÃºmero de registros duplicados.

## 5. DistribuciÃ³n de proximidad

| CategorÃ­a | Pares | Porcentaje |
|---|---:|---:|
| Distancia igual a 1 | 1,620 | 1.08 % |
| Distancia entre 2 y 10 | 6,841 | 4.58 % |
| Distancia mayor que 10 | 140,972 | 94.34 % |
| **Total** | **149,433** | **100 %** |

Se observa que el 94.34 % de las distancias entre apariciones supera las diez filas.

Esto evidencia que los duplicados exactos no se encuentran exclusivamente concentrados en bloques consecutivos.

## 6. AnÃ¡lisis por grupos

Se analizaron los 95,078 grupos identificados.

| Indicador | Grupos | Porcentaje |
|---|---:|---:|
| Con al menos una apariciÃ³n consecutiva | 1,598 | 1.68 % |
| Sin apariciones consecutivas | 93,480 | 98.32 % |
| **Total** | **95,078** | **100 %** |

Un grupo se considera con apariciones consecutivas cuando al menos dos de sus registros tienen una distancia igual a 1.

## 7. EstadÃ­sticas de las distancias

| EstadÃ­stico | Resultado |
|---|---:|
| Cantidad de distancias | 149,433 |
| Media | 12,808.79 |
| DesviaciÃ³n estÃ¡ndar | 28,778.72 |
| MÃ­nimo | 1 |
| Percentil 25 | 345 |
| Mediana | 2,475 |
| Percentil 75 | 9,809 |
| Percentil 90 | 34,204.40 |
| Percentil 95 | 70,846 |
| Percentil 99 | 154,707.24 |
| MÃ¡ximo | 264,932 |

La mediana indica que el 50 % de las distancias es igual o inferior a 2,475 filas.

La diferencia entre la media y la mediana refleja una distribuciÃ³n con distancias elevadas que incrementan el promedio.

## 8. Casos relevantes

### 8.1. Loreto, 2011

Los grupos con mayor cantidad de repeticiones se concentran principalmente en:

- Departamento: LORETO.
- Provincia: MAYNAS.
- Distrito: IQUITOS.

Se identificÃ³ un grupo con 27 apariciones y otros grupos con 26, 25 y 22 apariciones.

En algunos casos, las distancias entre apariciones alcanzan varios miles de filas.

Este resultado coincide con los anÃ¡lisis anteriores de duplicados por aÃ±o, departamento, provincia y distrito.

### 8.2. La Esperanza, 2024

Se identificÃ³ un grupo con las siguientes caracterÃ­sticas:

| Indicador | Resultado |
|---|---:|
| AÃ±o | 2024 |
| Departamento | LA LIBERTAD |
| Provincia | TRUJILLO |
| Distrito | LA ESPERANZA |
| Repeticiones | 2 |
| Primera apariciÃ³n | 759,345 |
| Ãšltima apariciÃ³n | 1,024,277 |
| Distancia total | 264,932 |

Este caso presenta la mayor distancia total identificada entre la primera y Ãºltima apariciÃ³n de un grupo.

### 8.3. Otros casos relevantes

TambiÃ©n se identificaron grupos con grandes distancias en:

- La Esperanza, La Libertad, 2024.
- Tarapoto, San MartÃ­n, 2024.

Estos casos requieren revisiÃ³n adicional si se busca determinar el origen de las repeticiones.

## 9. Archivos generados

La auditorÃ­a genera tres informes:

| Archivo | DescripciÃ³n |
|---|---|
| `data/reports/posiciones_duplicados.csv` | Posiciones y distancias de las apariciones de los registros duplicados. |
| `data/reports/resumen_posiciones_duplicados.csv` | Resumen estadÃ­stico por grupo de duplicados. |
| `data/reports/ejemplos_grupos_duplicados.csv` | Registros pertenecientes a los 100 grupos con mayor nÃºmero de repeticiones. |

Estos archivos se generan localmente y estÃ¡n excluidos del seguimiento de Git mediante las reglas de `.gitignore`.

## 10. InterpretaciÃ³n y limitaciones

Los resultados demuestran que los duplicados exactos presentan una distribuciÃ³n espacial amplia dentro del archivo.

Sin embargo, deben considerarse las siguientes limitaciones:

1. La coincidencia exacta de las 15 columnas no demuestra por sÃ­ sola que exista un registro epidemiolÃ³gico invÃ¡lido.
2. El dataset no dispone de un identificador Ãºnico de caso que permita determinar inequÃ­vocamente si dos filas representan el mismo evento epidemiolÃ³gico.
3. La distancia entre filas describe Ãºnicamente la posiciÃ³n fÃ­sica de los registros en el archivo.
4. No se puede establecer la causa de las repeticiones Ãºnicamente mediante este anÃ¡lisis.
5. Los registros deben conservarse hasta contar con criterios epidemiolÃ³gicos y documentales que justifiquen cualquier exclusiÃ³n.

## 11. ConclusiÃ³n

La auditorÃ­a identificÃ³ 95,078 grupos de duplicados exactos, que comprenden 244,511 registros del dataset original.

Se analizaron 149,433 distancias entre apariciones consecutivas de cada grupo. El 94.34 % de estas distancias supera las diez filas, mientras que el 98.32 % de los grupos no presenta ninguna apariciÃ³n consecutiva.

Los resultados indican que los duplicados estÃ¡n ampliamente distribuidos dentro del archivo y no corresponden exclusivamente a bloques de registros repetidos de manera consecutiva.

Por tanto, se recomienda mantener los registros originales y continuar investigando las posibles causas de las duplicaciones antes de aplicar cualquier procedimiento de eliminaciÃ³n.

**La auditorÃ­a es diagnÃ³stica y no produce modificaciones sobre el dataset original.**

# Informe maestro de calidad del dataset de dengue

## 1. Identificación

| Indicador | Resultado |
|---|---|
| Proyecto | EPIDEMIA-DATA-AI |
| Archivo original | datos_abiertos_vigilancia_dengue_2000_2025_0.csv |
| SHA-256 | `7865e8b2f5a7aef1e8dce159444891f2c2e59b311d574f28c55aaca5a9abb8ba` |
| Registros | 1,065,274 |
| Columnas | 15 |
| Periodo | 2000-2025 |
| Estado | Validación estructural correcta con observaciones pendientes |

## 2. Resumen ejecutivo

El dataset contiene 1,065,274 registros y 15 columnas correspondientes a la vigilancia epidemiológica del dengue en Perú entre 2000 y 2025.

Se realizaron auditorías de duplicados, edades, variables geográficas, códigos territoriales y consistencia temporal.

La limpieza geográfica controlada corrigió 16 equivalencias verificadas con el catálogo UBIGEO del INEI. La validación independiente confirmó que se conservaron todas las filas y columnas y que no existen diferencias no autorizadas.

La validación estructural fue satisfactoria. Sin embargo, permanecen anomalías que requieren investigación y no deben corregirse sin evidencia adicional.

## 3. Valores nulos

| Columna | Registros nulos | Porcentaje |
|---|---:|---:|
| departamento | 0 | 0.0000 % |
| provincia | 0 | 0.0000 % |
| distrito | 0 | 0.0000 % |
| localidad | 123,635 | 11.6059 % |
| enfermedad | 0 | 0.0000 % |
| ano | 0 | 0.0000 % |
| semana | 0 | 0.0000 % |
| diagnostic | 0 | 0.0000 % |
| tipo_dx | 0 | 0.0000 % |
| diresa | 23 | 0.0022 % |
| ubigeo | 0 | 0.0000 % |
| localcod | 149,652 | 14.0482 % |
| edad | 0 | 0.0000 % |
| tipo_edad | 0 | 0.0000 % |
| sexo | 0 | 0.0000 % |

La suma de nulos por columna es 273,310. Esta suma no representa necesariamente filas únicas, porque un mismo registro puede contener más de un valor nulo.

## 4. Auditoría de duplicados

| Indicador | Resultado |
|---|---:|
| Grupos duplicados exactos | 95,078 |
| Filas pertenecientes a grupos duplicados | 244,511 |
| Copias adicionales | 149,433 |
| Porcentaje de copias adicionales | 14.03 % |
| Pares de apariciones analizados | 149,433 |
| Distancias mayores de 10 filas | 140,972 (94.34 %) |
| Grupos sin apariciones consecutivas | 93,480 (98.32 %) |

La coincidencia exacta de las 15 columnas no demuestra por sí sola que dos registros representen el mismo caso epidemiológico. No existe un identificador único de paciente o caso que permita resolverlo.

**Decisión:** conservar los registros y no aplicar deduplicación automática.

## 5. Auditoría de edades

| Indicador | Resultado |
|---|---:|
| Edades negativas | 0 |
| Edades adultas mayores de 120 | 12 |
| Porcentaje de anomalías | 0.00110 % |

Los 12 registros anómalos se conservan para revisión. No se estiman ni sustituyen edades sin evidencia documental.

## 6. Auditoría geográfica

| Indicador | Resultado |
|---|---:|
| Equivalencias verificadas | 16 |
| Correcciones provinciales | 17,142 |
| Correcciones distritales | 30,316 |
| Filas únicas afectadas | 43,015 |
| Transformaciones registradas | 47,458 |
| Localidades dañadas pendientes | 336 |

Las correcciones se contrastaron con el catálogo UBIGEO del INEI. Se conservaron intactos los nombres de localidad porque requieren una validación independiente.

## 7. Auditoría de códigos

### 7.1. DIRESA

- 32 códigos distintos.
- 23 valores nulos.
- Conservación como texto.
- Combinaciones históricas pendientes de validación.

### 7.2. LOCALCOD

- 149,652 valores nulos.
- 2,658 registros no numéricos.
- 99 códigos no numéricos distintos.
- 25,605 registros con valor `0`.
- Tres registros con códigos atípicos de ocho caracteres.

Los códigos se conservan como texto. No se eliminan letras, ceros ni valores nulos.

### 7.3. UBIGEO

- 662 códigos distintos.
- 1,065,274 registros con longitud de seis caracteres.
- Cero códigos de cinco caracteres.
- Cero valores nulos.

No se aplica `zfill`, porque la auditoría tipada confirmó que los códigos ya tienen seis caracteres.

## 8. Auditoría temporal

| Indicador | Resultado |
|---|---:|
| Semana mínima | 1 |
| Semana máxima | 53 |
| Registros con semana 53 | 2,240 |
| Semanas fuera del rango 1-53 | 0 |

Se conserva la semana 53. Su correspondencia con los calendarios epidemiológicos oficiales requiere validación adicional.

## 9. Validación del dataset procesado

| Verificación | Resultado |
|---|---|
| Mismas filas | Correcto |
| Mismo orden de columnas | Correcto |
| Columnas esperadas | Correcto |
| Filas sin correspondencia | 0 |
| Diferencias no autorizadas | 0 |
| Correcciones geográficas válidas | Correcto |
| Localidad preservada | Correcto |

La comparación se realizó en 11 bloques de hasta 100,000 registros.

## 10. Decisiones de limpieza

- Se conserva intacto el dataset original.
- No se eliminan registros duplicados automáticamente.
- No se modifican las edades anómalas.
- Se conservan los valores nulos.
- Se mantienen DIRESA, UBIGEO y LOCALCOD como texto.
- Se corrigen únicamente las equivalencias geográficas verificadas.
- Las localidades dañadas permanecen pendientes de revisión.

## 11. Actividades pendientes

1. Investigar el origen de los duplicados.
2. Validar las edades anómalas.
3. Revisar las localidades con caracteres dañados.
4. Contrastar las combinaciones de DIRESA con fuentes históricas.
5. Investigar los códigos atípicos de LOCALCOD.
6. Validar la semana 53 con el calendario epidemiológico oficial.
7. Definir criterios epidemiológicos antes de cualquier deduplicación.

## 12. Conclusión

La auditoría permitió identificar y documentar las principales observaciones de calidad del dataset.

La limpieza geográfica controlada y su validación independiente fueron satisfactorias: se conservaron 1,065,274 registros, las 15 columnas y la integridad de los campos no autorizados para modificación.

El dataset procesado está estructuralmente validado, pero mantiene observaciones pendientes. Por tanto, no debe considerarse libre de anomalías ni completamente preparado para entrenamiento de modelos hasta completar las siguientes etapas de evaluación y preparación.

---

**Documento generado automáticamente por `generar_informe_calidad.py`.**

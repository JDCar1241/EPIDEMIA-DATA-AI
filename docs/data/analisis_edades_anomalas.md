# Análisis de edades anómalas del dataset de dengue

## 1. Objetivo

Identificar y analizar registros que presentan edades superiores a 120 años cuando `tipo_edad = A`, mediante una revisión estadística y contextual por departamento, provincia, distrito, año y semana epidemiológica.

## 2. Resultados generales

El dataset contiene 1,065,274 registros.

Se identificaron:
- 12 registros con edades superiores a 120 años y `tipo_edad = A`.
- 0 registros con edades negativas.
- Las 12 anomalías representan aproximadamente el 0.00113 % del dataset.

## 3. Distribución geográfica y temporal

Las anomalías se distribuyen de la siguiente manera:

- Piura: 10 registros, correspondientes a 2017.
- Tumbes: 1 registro, correspondiente a 2017.
- Cusco: 1 registro, correspondiente a 2022.

Se observa una concentración de registros anómalos en Piura durante 2017, particularmente en los distritos de Cura Mori, Castilla y Piura.

## 4. Análisis contextual por semana

Se compararon las edades anómalas con las edades válidas de adultos registrados en el mismo distrito, año y semana epidemiológica.

Los resultados muestran que las edades sospechosas superan considerablemente las edades máximas válidas de sus respectivos grupos.

Por ejemplo:

- Castilla, semana 13 de 2017: edad anómala de 814 años frente a una edad máxima válida de 97.
- Cura Mori, semana 20 de 2017: edades anómalas de 71,963,641, 41,964,604 y 419,454 años frente a una edad máxima válida de 81.
- Pichari, semana 16 de 2022: edad anómala de 35,109 años frente a una edad máxima válida de 51.

El caso de La Cruz, Tumbes, presenta solamente un registro válido en la misma semana, por lo que su referencia estadística debe interpretarse con cautela.

## 5. Posibles causas

Las anomalías podrían estar relacionadas con errores de digitación, problemas de formato o inconsistencias durante el registro o procesamiento de los datos.

No existe evidencia suficiente para reconstruir las edades originales.

## 6. Decisión de limpieza

Se establecen las siguientes decisiones:

1. Conservar los 12 registros en el dataset original.
2. No sustituir las edades por valores estimados.
3. No eliminar los registros automáticamente.
4. Marcar las edades como anomalías pendientes de validación.
5. Conservar la posición original de cada registro mediante `fila_dataset`.
6. Mantener los resultados de auditoría en archivos CSV independientes.

## 7. Archivos generados

- `data/reports/contexto_edades_anomalas.csv`
- `data/reports/detalle_edades_anomalas.csv`
- `data/reports/edades_anomalas_por_semana.csv`
- `data/reports/detalle_edades_por_semana.csv`

## 8. Conclusión

Se identificaron 12 registros con edades incompatibles con el rango esperado para la variable de edad adulta.

El análisis contextual confirmó que estos valores son considerablemente superiores a las edades observadas en sus respectivos grupos geográficos y temporales.

Se recomienda mantenerlos identificados como anomalías pendientes de validación, sin modificar el dataset original ni introducir valores que no puedan justificarse mediante una fuente oficial.
# Análisis de la variable LOCALCOD

## 1. Objetivo

Investigar la estructura, distribución y calidad de los valores de la variable `localcod` del dataset oficial de vigilancia epidemiológica del dengue de Perú, correspondiente al periodo 2000-2025.

## 2. Resultados generales

La variable presenta los siguientes resultados:

- Registros totales: 1,065,274.
- Valores nulos: 149,652.
- Registros con valores no numéricos: 2,658.
- Códigos no numéricos diferentes: 99.
- Registros con el valor `0`: 25,605.

Los valores no numéricos representan aproximadamente el 0.25 % del dataset.

## 3. Estructura de los códigos no numéricos

Se identificaron 2,658 registros con valores que contienen letras.

La distribución geográfica es:

| Departamento | Provincia | Registros |
|---|---|---:|
| CUSCO | LA CONVENCION | 2,652 |
| AMAZONAS | BAGUA | 3 |
| UCAYALI | CORONEL PORTILLO | 3 |

El 99.77 % de estos registros corresponde al departamento de Cusco, principalmente a la provincia de La Convención.

Se encontraron códigos como:

- `080901X089`
- `080918X023`
- `080916X003`
- `010206A201`
- `250101A202`

En varios casos, los seis primeros caracteres coinciden con el UBIGEO del distrito.

Este patrón requiere validación con la documentación oficial antes de establecer su significado.

## 4. Valores atípicos identificados

Se identificaron tres registros con códigos de ocho caracteres:

| LOCALCOD | UBIGEO | Departamento | Distrito |
|---|---|---|---|
| 16020100 | 160201 | LORETO | YURIMAGUAS |
| PUCALLPA | 250105 | UCAYALI | YARINACOCHA |
| PUCALLPA | 250101 | UCAYALI | CALLERIA |

Estos valores se conservarán sin modificaciones y se marcarán para revisión.

## 5. Decisiones de preparación

| Situación | Tratamiento |
|---|---|
| Códigos numéricos | Conservar como texto |
| Códigos alfanuméricos | Conservar como texto |
| Códigos de ocho caracteres | Conservar y marcar para revisión |
| Valor PUCALLPA | Conservar y marcar para revisión |
| Valor 0 | Conservar provisionalmente |
| Valores nulos | Mantener como nulos |

No se eliminarán registros ni se modificarán códigos sin evidencia documental.

## 6. Conclusión

La variable `localcod` presenta diferentes estructuras de codificación. Los valores alfanuméricos no deben considerarse automáticamente errores, ya que muestran una concentración geográfica y patrones que podrían corresponder a identificadores de localidades.

Para preservar la integridad de la información, la variable se tratará como texto durante el procesamiento. Los valores atípicos se documentarán y se mantendrán disponibles para futuras verificaciones.
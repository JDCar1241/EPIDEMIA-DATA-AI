# Política de limpieza y preparación del dataset de dengue

## 1. Objetivo

Establecer reglas técnicas para limpiar y preparar el dataset oficial de vigilancia epidemiológica del dengue de Perú, correspondiente al periodo 2000-2025.

La preparación debe mejorar la calidad de los datos sin alterar injustificadamente la información epidemiológica original.

## 2. Fuente de información

- Archivo original: `datos_abiertos_vigilancia_dengue_2000_2025_0.csv`
- Registros originales: 1,065,274.
- Columnas: 15.
- Periodo: 2000-2025.
- Codificación: UTF-8 con BOM.
- Separador: coma.

El archivo original se conservará sin modificaciones.

## 3. Reglas de limpieza

### 3.1. Registros duplicados

Hallazgo:
- Se identificaron 149,433 copias adicionales de registros exactamente iguales al comparar las 15 columnas.

Decisión:
- No eliminar duplicados automáticamente.
- Investigar si representan casos epidemiológicos diferentes con atributos idénticos.
- Buscar documentación sobre la metodología de registro de la fuente oficial.
- Mantener los registros originales mientras no exista evidencia suficiente para justificar su eliminación.

### 3.2. Edades anómalas

Hallazgo:
- Se identificaron 12 registros con `tipo_edad = A` y `edad > 120`.
- No se identificaron edades negativas.

Decisión:
- Marcar los 12 registros como anomalías.
- No corregir sus edades mediante estimaciones.
- No eliminar los registros del archivo original.
- Conservar los valores originales para facilitar su revisión.

### 3.3. Valores nulos

Hallazgos:
- `localidad`: 123,635 valores nulos.
- `localcod`: 149,652 valores nulos.
- `diresa`: 23 valores nulos.

Decisión:
- No reemplazar valores nulos por información inventada.
- No eliminar registros por presentar valores nulos en estas columnas.
- Mantener los valores faltantes y documentar su frecuencia.
- Evaluar su tratamiento según las necesidades del análisis posterior.

### 3.4. Caracteres especiales dañados

Hallazgo:
- Se identificó el carácter de reemplazo `�` en nombres de provincias, distritos y localidades.

Decisión:
- No realizar reemplazos masivos.
- Contrastar los nombres de provincias y distritos con catálogos geográficos oficiales.
- Revisar individualmente los nombres de localidades.
- Registrar cualquier corrección con su valor original y su fuente de validación.

### 3.5. Códigos UBIGEO

Hallazgo inicial:
- Una revisión preliminar identificó 126,491 registros aparentemente con códigos UBIGEO de cinco caracteres.

Verificación posterior:
- Se comprobó que el resultado inicial se debía a la inferencia automática de tipos numéricos de pandas.
- Al cargar `ubigeo` directamente como texto, se verificó que los 1,065,274 registros tienen códigos de seis caracteres.
- No se encontraron códigos de cinco caracteres ni valores nulos.
- Se identificaron 662 códigos UBIGEO diferentes.
- No se encontraron códigos asociados a más de un departamento, provincia o distrito en la auditoría realizada.

Decisión:
- Mantener UBIGEO como texto.
- No aplicar `zfill()` ni completar códigos con ceros artificialmente.
- No modificar los códigos UBIGEO, porque la revisión confirmó que todos conservan seis caracteres.
- Mantener la carga tipada de las columnas de códigos en todos los procesos de auditoría y preparación.

### 3.6. Códigos DIRESA

Hallazgo:
- Se identificaron 23 valores nulos.
- Existen códigos asociados a diferentes departamentos.
- Algunas asociaciones minoritarias podrían corresponder a cambios históricos o inconsistencias.

Decisión:
- Mantener DIRESA como texto.
- No completar los valores nulos mediante inferencias.
- No corregir asociaciones históricas sin consultar fuentes oficiales.
- Documentar las inconsistencias detectadas.

### 3.7. Códigos LOCALCOD

Hallazgo:
- Se encontraron códigos numéricos, alfanuméricos, valores iguales a `0` y valores nulos.
- Se identificaron tres registros con códigos de ocho caracteres que requieren revisión.

Decisión:
- Mantener LOCALCOD como texto.
- No eliminar letras ni convertir los códigos a números.
- Conservar los valores iguales a `0`.
- Mantener los valores nulos.
- Investigar los códigos atípicos antes de considerar cualquier corrección.

### 3.8. Semanas epidemiológicas

Hallazgo:
- Los valores de semana se encuentran entre 1 y 53.
- Se identificaron 2,240 registros correspondientes a la semana 53.
- No se encontraron semanas menores que 1 ni mayores que 53.

Decisión:
- Conservar la semana 53.
- No considerarla inválida sin consultar el calendario epidemiológico oficial correspondiente a cada año.

## 4. Principios de preparación

1. Conservar siempre el dataset original.
2. No eliminar registros sin justificación técnica.
3. No inventar ni imputar información sin una metodología documentada.
4. Mantener los códigos geográficos como cadenas de texto.
5. Registrar las transformaciones realizadas.
6. Permitir reproducir el proceso mediante scripts de Python.
7. Comparar el dataset original con el procesado.
8. Documentar las anomalías que no puedan resolverse.

## 5. Resultado esperado

La etapa de preparación deberá generar:

- Un dataset procesado en `data/processed/`.
- Un registro de las transformaciones realizadas.
- Un informe de calidad posterior a la limpieza.
- Un resumen de registros conservados, modificados y marcados para revisión.

El archivo original permanecerá en `data/raw/` y no será sobrescrito.

## 6. Estado de las decisiones

Las decisiones descritas son provisionales cuando requieren contrastación con catálogos, calendarios o documentación oficial.

No se ejecutarán correcciones irreversibles hasta contar con evidencia suficiente.

**Responsable:** Integrante 2 - Exploración, calidad, limpieza y preparación de datos.

**Proyecto:** EPIDEMIA DATA AI.

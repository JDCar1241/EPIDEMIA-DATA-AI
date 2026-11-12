# Procedencia y descripción de la fuente de datos

## 1. Fuente oficial

- **Nombre:** Vigilancia Epidemiológica de dengue.
- **Institución:** Plataforma Nacional de Datos Abiertos del Estado Peruano.
- **Archivo:** `datos_abiertos_vigilancia_dengue_2000_2025.csv`
- **Formato:** CSV.
- **Tamaño publicado:** 112.41 MB.
- **Fecha de actualización indicada en el portal:** 22 de octubre de 2026.
- **URL:** https://www.datosabiertos.gob.pe/dataset/vigilancia-epidemiol%C3%B3gica-de-dengue/resource/79e21c8d-3a94-4ac5-b234-bace71fe9675

## 2. Características del archivo analizado

- **Registros:** 1,065,274.
- **Columnas:** 15.
- **Periodo:** 2000-2025.
- **Codificación detectada:** UTF-8 con BOM.
- **Separador:** coma.

## 3. Observaciones iniciales de calidad

- Se identificaron valores nulos en `localcod`, `localidad` y `diresa`.
- Se detectaron 149,433 copias adicionales en grupos de filas exactamente iguales.
- Se encontraron 12 registros con edades superiores a 120 años y unidad de edad en años.
- Se identificaron códigos UBIGEO de cinco dígitos.
- Se detectaron caracteres de reemplazo (`�`) en nombres geográficos y localidades.

## 4. Criterios de conservación

El archivo original se conservará sin modificaciones.

No se eliminarán registros duplicados ni se corregirán valores anómalos sin una justificación técnica y documental.

Las transformaciones se aplicarán únicamente sobre copias procesadas del dataset.
## 5. Integridad del archivo original

- **Algoritmo:** SHA-256.
- **Hash:** `7865E8B2F5A7AEF1E8DCE159444891F2C2E59B311D574F28C55AACA5A9ABB8BA`.

Este valor permite identificar la versión exacta del archivo local analizado.
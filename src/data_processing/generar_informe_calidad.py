
from pathlib import Path
from datetime import datetime
import hashlib
import json


# ============================================================
# CONFIGURACIÓN
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ORIGINAL = (
    BASE_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

ARCHIVO_VALIDACION = (
    BASE_DIR
    / "data"
    / "reports"
    / "validacion_dataset_procesado.json"
)

ARCHIVO_PRELIMINAR = (
    BASE_DIR
    / "data"
    / "reports"
    / "informe_limpieza_preliminar.json"
)

ARCHIVO_JSON = (
    BASE_DIR
    / "data"
    / "reports"
    / "reporte_calidad.json"
)

ARCHIVO_MARKDOWN = (
    BASE_DIR
    / "docs"
    / "data"
    / "informe_calidad_dataset.md"
)

TOTAL_REGISTROS_ESPERADO = 1_065_274

COLUMNAS_ESPERADAS = [
    "departamento",
    "provincia",
    "distrito",
    "localidad",
    "enfermedad",
    "ano",
    "semana",
    "diagnostic",
    "tipo_dx",
    "diresa",
    "ubigeo",
    "localcod",
    "edad",
    "tipo_edad",
    "sexo",
]


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def cargar_json(ruta):
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {ruta}"
        )

    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        return json.load(archivo)


def calcular_porcentaje(cantidad, total):
    if total == 0:
        return 0.0

    return round(cantidad / total * 100, 4)


def calcular_sha256(ruta):
    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:
        for bloque in iter(
            lambda: archivo.read(1024 * 1024),
            b""
        ):
            sha256.update(bloque)

    return sha256.hexdigest()


def verificar(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def guardar_json(datos):
    ARCHIVO_JSON.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ARCHIVO_JSON,
        "w",
        encoding="utf-8"
    ) as archivo:
        json.dump(
            datos,
            archivo,
            ensure_ascii=False,
            indent=4
        )


def guardar_markdown(contenido):
    ARCHIVO_MARKDOWN.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ARCHIVO_MARKDOWN,
        "w",
        encoding="utf-8"
    ) as archivo:
        archivo.write(contenido)


# ============================================================
# CONSTRUCCIÓN DEL INFORME
# ============================================================

def construir_informe():

    print("=" * 75)
    print("GENERACIÓN DEL INFORME MAESTRO DE CALIDAD")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. Verificar archivos
    # --------------------------------------------------------

    print("\n1. Comprobando archivos de entrada...")

    verificar(
        ARCHIVO_ORIGINAL.exists(),
        "No existe el dataset original."
    )

    validacion = cargar_json(ARCHIVO_VALIDACION)
    preliminar = cargar_json(ARCHIVO_PRELIMINAR)

    sha256_real = calcular_sha256(ARCHIVO_ORIGINAL)

    verificar(
        sha256_real.lower()
        == preliminar["sha256_original"].lower(),
        "El SHA-256 del dataset no coincide con el informe preliminar."
    )

    contenido = validacion["contenido"]
    resultados = validacion["resultado"]

    total = contenido["filas_originales"]

    verificar(
        total == TOTAL_REGISTROS_ESPERADO,
        "La cantidad de registros no coincide con la esperada."
    )

    verificar(
        contenido["filas_originales"]
        == contenido["filas_procesadas"],
        "El total de filas originales y procesadas no coincide."
    )

    verificar(
        contenido["filas_sin_correspondencia"] == 0,
        "Existen filas sin correspondencia."
    )

    verificar(
        contenido["filas_con_diferencias_no_autorizadas"] == 0,
        "Existen diferencias no autorizadas."
    )

    verificar(
        all(resultados.values()),
        "La validación integral contiene resultados negativos."
    )

    print("Dataset original localizado.")
    print("SHA-256 verificado.")
    print("Informe de validación leído.")
    print("Informe preliminar leído.")

    # --------------------------------------------------------
    # 2. Estructura
    # --------------------------------------------------------

    print("\n2. Consolidando estructura...")

    estructura = {
        "total_registros": total,
        "total_columnas": len(COLUMNAS_ESPERADAS),
        "columnas": COLUMNAS_ESPERADAS,
        "periodo": {
            "desde": 2000,
            "hasta": 2025
        },
        "archivo_original": ARCHIVO_ORIGINAL.name,
        "sha256": sha256_real,
    }

    # --------------------------------------------------------
    # 3. Valores nulos
    # --------------------------------------------------------

    print("\n3. Consolidando valores nulos...")

    nulos = contenido["nulos_por_columna"]

    nulos_detalle = {}

    for columna, cantidad in nulos.items():
        nulos_detalle[columna] = {
            "cantidad": cantidad,
            "porcentaje": calcular_porcentaje(
                cantidad,
                total
            )
        }

    total_nulos_por_columna = sum(nulos.values())

    # Una fila puede tener nulos en varias columnas.
    # Por eso no se interpreta esta suma como filas únicas.

    # --------------------------------------------------------
    # 4. Duplicados
    # --------------------------------------------------------

    print("\n4. Incorporando auditoría de duplicados...")

    duplicados = preliminar["duplicados"]

    copias_adicionales = duplicados["copias_adicionales"]
    filas_grupos = duplicados["filas_en_grupos_duplicados"]

    grupos_duplicados = 95_078

    duplicados_detalle = {
        "grupos_duplicados": grupos_duplicados,
        "filas_en_grupos_duplicados": filas_grupos,
        "copias_adicionales": copias_adicionales,
        "porcentaje_copias_adicionales": calcular_porcentaje(
            copias_adicionales,
            total
        ),
        "porcentaje_filas_en_grupos": calcular_porcentaje(
            filas_grupos,
            total
        ),
        "pares_apariciones_analizados": 149_433,
        "pares_consecutivos": 1_620,
        "pares_distancia_2_a_10": 6_841,
        "pares_distancia_mayor_10": 140_972,
        "porcentaje_distancias_mayores_10": 94.34,
        "grupos_con_apariciones_consecutivas": 1_598,
        "grupos_sin_apariciones_consecutivas": 93_480,
        "porcentaje_grupos_sin_apariciones_consecutivas": 98.32,
        "eliminacion_automatica": False,
    }

    # --------------------------------------------------------
    # 5. Edades
    # --------------------------------------------------------

    print("\n5. Incorporando anomalías de edades...")

    edades = preliminar["edades"]

    edades_detalle = {
        "edades_negativas": edades["edades_negativas"],
        "edades_adultas_mayores_120": edades[
            "edades_adultas_mayores_120"
        ],
        "registros_para_revision": edades[
            "total_registros_para_revision"
        ],
        "porcentaje_anomalias": calcular_porcentaje(
            edades["total_registros_para_revision"],
            total
        ),
        "correccion_automatica": False,
        "decision": "Conservar y marcar para revisión",
    }

    # --------------------------------------------------------
    # 6. Geografía
    # --------------------------------------------------------

    print("\n6. Incorporando resultados geográficos...")

    geografia = {
        "equivalencias_verificadas": 16,
        "provincias_corregidas": contenido[
            "correcciones_geograficas_validas"
        ]["provincia"],
        "distritos_corregidos": contenido[
            "correcciones_geograficas_validas"
        ]["distrito"],
        "filas_unicas_afectadas": 43_015,
        "transformaciones": 47_458,
        "correcciones_provinciales_invalidas": contenido[
            "correcciones_geograficas_no_validas"
        ]["provincia"],
        "correcciones_distritales_invalidas": contenido[
            "correcciones_geograficas_no_validas"
        ]["distrito"],
        "localidades_con_caracteres_danados": contenido[
            "caracteres_reemplazo"
        ]["localidad"],
        "localidad_modificada": False,
        "fuente_validacion": "Catálogo UBIGEO del INEI",
    }

    # --------------------------------------------------------
    # 7. DIRESA, LOCALCOD y UBIGEO
    # --------------------------------------------------------

    print("\n7. Incorporando auditorías de códigos...")

    codigos = {
        "diresa": {
            "valores_nulos": nulos["diresa"],
            "codigos_distintos": 32,
            "registros_no_nulos": total - nulos["diresa"],
            "conservacion_como_texto": True,
            "correccion_automatica": False,
        },
        "localcod": {
            "valores_nulos": nulos["localcod"],
            "registros_no_numericos": 2_658,
            "codigos_no_numericos_distintos": 99,
            "registros_con_valor_cero": 25_605,
            "codigos_atipicos_de_ocho_caracteres": 3,
            "conservacion_como_texto": True,
            "correccion_automatica": False,
        },
        "ubigeo": {
            "codigos_distintos": 662,
            "longitud_correcta": 6,
            "registros_con_longitud_incorrecta": contenido[
                "ubigeos_de_5_caracteres"
            ],
            "valores_nulos": nulos["ubigeo"],
            "conservacion_como_texto": True,
            "normalizacion_zfill": False,
        }
    }

    # --------------------------------------------------------
    # 8. Semanas epidemiológicas
    # --------------------------------------------------------

    print("\n8. Incorporando auditoría temporal...")

    semanas = {
        "semana_minima": 1,
        "semana_maxima": 53,
        "registros_semana_53": 2_240,
        "semanas_fuera_de_rango": contenido[
            "semanas_fuera_de_rango"
        ],
        "conservar_semana_53": True,
        "validacion_calendario_epidemiologico": (
            "Pendiente de contraste con calendario oficial"
        ),
    }

    # --------------------------------------------------------
    # 9. Resultado de validación
    # --------------------------------------------------------

    print("\n9. Consolidando validación final...")

    validacion_detalle = {
        "resultado": validacion["resultado"],
        "filas_originales": contenido["filas_originales"],
        "filas_procesadas": contenido["filas_procesadas"],
        "filas_sin_correspondencia": contenido[
            "filas_sin_correspondencia"
        ],
        "diferencias_no_autorizadas": contenido[
            "filas_con_diferencias_no_autorizadas"
        ],
        "diferencias_por_columna": contenido[
            "diferencias_por_columna"
        ],
        "columnas_nulas": nulos,
        "caracteres_reemplazo_restantes": contenido[
            "caracteres_reemplazo"
        ],
        "edades_adultas_mayores_120": contenido[
            "edades_adultas_mayores_120"
        ],
        "edades_negativas": contenido["edades_negativas"],
        "semanas_fuera_de_rango": contenido[
            "semanas_fuera_de_rango"
        ],
        "ubigeos_de_cinco_caracteres": contenido[
            "ubigeos_de_5_caracteres"
        ],
    }

    # --------------------------------------------------------
    # 10. Estado general
    # --------------------------------------------------------

    informe = {
        "proyecto": "EPIDEMIA-DATA-AI",
        "tipo_informe": "Informe maestro de calidad del dataset",
        "fecha_generacion": datetime.now().astimezone().isoformat(),
        "estado": "VALIDACION_ESTRUCTURAL_CORRECTA_CON_OBSERVACIONES_PENDIENTES",
        "estructura": estructura,
        "valores_nulos": {
            "detalle_por_columna": nulos_detalle,
            "suma_de_nulos_por_columna": total_nulos_por_columna,
            "advertencia": (
                "La suma puede contar varias veces una misma fila "
                "si contiene nulos en más de una columna."
            )
        },
        "duplicados": duplicados_detalle,
        "edades": edades_detalle,
        "geografia": geografia,
        "codigos": codigos,
        "semanas_epidemiologicas": semanas,
        "validacion_dataset_procesado": validacion_detalle,
        "decisiones": {
            "dataset_original_modificado": False,
            "filas_eliminadas": 0,
            "columnas_eliminadas": 0,
            "duplicados_eliminados": 0,
            "edades_corregidas": 0,
            "localidades_corregidas": 0,
            "correcciones_geograficas_aplicadas": 47_458,
        },
        "pendientes": [
            "Investigar el origen de los duplicados exactos.",
            "Validar las 12 edades anómalas con la fuente.",
            "Revisar las 336 localidades con caracteres dañados.",
            "Validar las combinaciones históricas de DIRESA.",
            "Investigar los códigos atípicos de LOCALCOD.",
            "Contrastar la semana epidemiológica 53 con el calendario oficial.",
            "Definir criterios epidemiológicos antes de deduplicar.",
        ],
    }

    # --------------------------------------------------------
    # 11. Generar Markdown
    # --------------------------------------------------------

    print("\n10. Generando documentación Markdown...")

    markdown = f"""# Informe maestro de calidad del dataset de dengue

## 1. Identificación

| Indicador | Resultado |
|---|---|
| Proyecto | EPIDEMIA-DATA-AI |
| Archivo original | {ARCHIVO_ORIGINAL.name} |
| SHA-256 | `{sha256_real}` |
| Registros | {total:,} |
| Columnas | 15 |
| Periodo | 2000-2025 |
| Estado | Validación estructural correcta con observaciones pendientes |

## 2. Resumen ejecutivo

El dataset contiene {total:,} registros y 15 columnas correspondientes a la vigilancia epidemiológica del dengue en Perú entre 2000 y 2025.

Se realizaron auditorías de duplicados, edades, variables geográficas, códigos territoriales y consistencia temporal.

La limpieza geográfica controlada corrigió 16 equivalencias verificadas con el catálogo UBIGEO del INEI. La validación independiente confirmó que se conservaron todas las filas y columnas y que no existen diferencias no autorizadas.

La validación estructural fue satisfactoria. Sin embargo, permanecen anomalías que requieren investigación y no deben corregirse sin evidencia adicional.

## 3. Valores nulos

| Columna | Registros nulos | Porcentaje |
|---|---:|---:|
{chr(10).join(f"| {col} | {dato['cantidad']:,} | {dato['porcentaje']:.4f} % |" for col, dato in nulos_detalle.items())}

La suma de nulos por columna es {total_nulos_por_columna:,}. Esta suma no representa necesariamente filas únicas, porque un mismo registro puede contener más de un valor nulo.

## 4. Auditoría de duplicados

| Indicador | Resultado |
|---|---:|
| Grupos duplicados exactos | {grupos_duplicados:,} |
| Filas pertenecientes a grupos duplicados | {filas_grupos:,} |
| Copias adicionales | {copias_adicionales:,} |
| Porcentaje de copias adicionales | {duplicados_detalle['porcentaje_copias_adicionales']:.2f} % |
| Pares de apariciones analizados | 149,433 |
| Distancias mayores de 10 filas | 140,972 (94.34 %) |
| Grupos sin apariciones consecutivas | 93,480 (98.32 %) |

La coincidencia exacta de las 15 columnas no demuestra por sí sola que dos registros representen el mismo caso epidemiológico. No existe un identificador único de paciente o caso que permita resolverlo.

**Decisión:** conservar los registros y no aplicar deduplicación automática.

## 5. Auditoría de edades

| Indicador | Resultado |
|---|---:|
| Edades negativas | {edades_detalle['edades_negativas']} |
| Edades adultas mayores de 120 | {edades_detalle['edades_adultas_mayores_120']} |
| Porcentaje de anomalías | {edades_detalle['porcentaje_anomalias']:.5f} % |

Los 12 registros anómalos se conservan para revisión. No se estiman ni sustituyen edades sin evidencia documental.

## 6. Auditoría geográfica

| Indicador | Resultado |
|---|---:|
| Equivalencias verificadas | 16 |
| Correcciones provinciales | {geografia['provincias_corregidas']:,} |
| Correcciones distritales | {geografia['distritos_corregidos']:,} |
| Filas únicas afectadas | {geografia['filas_unicas_afectadas']:,} |
| Transformaciones registradas | {geografia['transformaciones']:,} |
| Localidades dañadas pendientes | {geografia['localidades_con_caracteres_danados']:,} |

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

La limpieza geográfica controlada y su validación independiente fueron satisfactorias: se conservaron {total:,} registros, las 15 columnas y la integridad de los campos no autorizados para modificación.

El dataset procesado está estructuralmente validado, pero mantiene observaciones pendientes. Por tanto, no debe considerarse libre de anomalías ni completamente preparado para entrenamiento de modelos hasta completar las siguientes etapas de evaluación y preparación.

---

**Documento generado automáticamente por `generar_informe_calidad.py`.**
"""

    # --------------------------------------------------------
    # 12. Guardar resultados
    # --------------------------------------------------------

    print("\n11. Guardando resultados...")

    guardar_json(informe)
    guardar_markdown(markdown)

    print("\n" + "=" * 75)
    print("INFORME MAESTRO GENERADO CORRECTAMENTE")
    print("=" * 75)

    print(f"Registros: {total:,}")
    print(f"Columnas: 15")
    print(f"Copias adicionales: {copias_adicionales:,}")
    print(f"Grupos duplicados: {grupos_duplicados:,}")
    print(f"Edades anómalas: {edades_detalle['registros_para_revision']}")
    print(f"Correcciones geográficas: {geografia['transformaciones']:,}")
    print(
        "Localidades pendientes: "
        f"{geografia['localidades_con_caracteres_danados']}"
    )

    print("\nArchivos generados:")
    print(ARCHIVO_JSON)
    print(ARCHIVO_MARKDOWN)

    print("\nDataset original: SIN MODIFICACIONES")
    print("Dataset procesado: SIN MODIFICACIONES")
    print("=" * 75)


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    try:
        construir_informe()

    except Exception as error:
        print("\nERROR AL GENERAR EL INFORME")
        print(f"Detalle: {error}")
        raise

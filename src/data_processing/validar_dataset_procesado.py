
from pathlib import Path
from itertools import zip_longest
import json

import pandas as pd


# ============================================================
# CONFIGURACIÓN
# ============================================================

RAIZ_PROYECTO = Path(__file__).resolve().parents[2]

ARCHIVO_ORIGINAL = (
    RAIZ_PROYECTO
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

ARCHIVO_PROCESADO = (
    RAIZ_PROYECTO
    / "data"
    / "processed"
    / "dengue_geografia_limpia.csv"
)

ARCHIVO_REPORTE = (
    RAIZ_PROYECTO
    / "data"
    / "reports"
    / "validacion_dataset_procesado.json"
)

TAMANO_BLOQUE = 100_000

COLUMNAS_TEXTO = [
    "departamento",
    "provincia",
    "distrito",
    "localidad",
    "enfermedad",
    "diagnostic",
    "tipo_dx",
    "diresa",
    "ubigeo",
    "localcod",
    "tipo_edad",
    "sexo",
]

COLUMNAS_NUMERICAS = [
    "ano",
    "semana",
    "edad",
]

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

COLUMNAS_GEO_CORREGIDAS = [
    "provincia",
    "distrito",
]

COLUMNAS_CARACTERES_DANADOS = [
    "provincia",
    "distrito",
    "localidad",
]


# ============================================================
# EQUIVALENCIAS GEOGRÁFICAS VERIFICADAS CON INEI
# ============================================================

CORRECCIONES_PROVINCIA = {
    "FERRE�AFE": "FERREÑAFE",
    "CA�ETE": "CAÑETE",
    "MARA�ON": "MARAÑÓN",
    "DATEM DEL MARA�ON": "DATEM DEL MARAÑÓN",
}

CORRECCIONES_DISTRITO = {
    "PARI�AS": "PARIÑAS",
    "LA TINGUI�A": "LA TINGUIÑA",
    "SA�A": "SAÑA",
    "I�APARI": "IÑAPARI",
    "BRE�A": "BREÑA",
    "CU�UMBUQUI": "CUÑUMBUQUI",
    "FERRE�AFE": "FERREÑAFE",
    "CA�ARIS": "CAÑARIS",
    "SAN VICENTE DE CA�ETE": "SAN VICENTE DE CAÑETE",
    "ZU�IGA": "ZÚÑIGA",
    "NEPE�A": "NEPEÑA",
    "KOS�IPATA": "KOSÑIPATA",
}


# ============================================================
# TIPOS DE DATOS
# ============================================================

def obtener_tipos():
    tipos = {
        columna: "string"
        for columna in COLUMNAS_TEXTO
    }

    tipos.update({
        columna: "int64"
        for columna in COLUMNAS_NUMERICAS
    })

    return tipos


def crear_lector(ruta):
    return pd.read_csv(
        ruta,
        encoding="utf-8-sig",
        sep=",",
        dtype=obtener_tipos(),
        chunksize=TAMANO_BLOQUE,
        low_memory=False,
    )


# ============================================================
# VALIDACIÓN DE ARCHIVOS
# ============================================================

def validar_archivos():

    archivos = [
        ARCHIVO_ORIGINAL,
        ARCHIVO_PROCESADO,
    ]

    for archivo in archivos:

        if not archivo.exists():
            raise FileNotFoundError(
                f"No se encontró el archivo: {archivo}"
            )

        if archivo.stat().st_size == 0:
            raise ValueError(
                f"El archivo está vacío: {archivo}"
            )


# ============================================================
# VALIDACIÓN DEL ESQUEMA
# ============================================================

def validar_esquema():

    columnas_originales = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        nrows=0,
    ).columns.tolist()

    columnas_procesadas = pd.read_csv(
        ARCHIVO_PROCESADO,
        encoding="utf-8-sig",
        nrows=0,
    ).columns.tolist()

    esquema = {
        "columnas_originales": columnas_originales,
        "columnas_procesadas": columnas_procesadas,
        "mismo_orden_columnas": (
            columnas_originales == columnas_procesadas
        ),
        "columnas_esperadas": (
            columnas_originales == COLUMNAS_ESPERADAS
            and columnas_procesadas == COLUMNAS_ESPERADAS
        ),
    }

    if not esquema["mismo_orden_columnas"]:
        raise ValueError(
            "Los archivos tienen diferentes columnas u orden."
        )

    if not esquema["columnas_esperadas"]:
        raise ValueError(
            "El esquema no coincide con las 15 columnas esperadas."
        )

    return esquema


# ============================================================
# COMPARACIÓN SEGURA DE SERIES
# ============================================================

def obtener_diferencias(serie_original, serie_procesada):

    diferentes = serie_original.ne(serie_procesada)

    nulos_diferentes = (
        serie_original.isna()
        != serie_procesada.isna()
    )

    return (
        diferentes.fillna(False)
        | nulos_diferentes
    )


# ============================================================
# VALIDACIÓN DE CORRECCIONES GEOGRÁFICAS
# ============================================================

def obtener_pares_geograficos_validos(
    columna,
    original,
    procesado,
):

    if columna == "provincia":
        equivalencias = CORRECCIONES_PROVINCIA

    elif columna == "distrito":
        equivalencias = CORRECCIONES_DISTRITO

    else:
        raise ValueError(
            f"Columna geográfica no reconocida: {columna}"
        )

    pares_validos = pd.Series(
        False,
        index=original.index,
    )

    for valor_original, valor_corregido in equivalencias.items():

        pares_validos |= (
            original.eq(valor_original).fillna(False)
            & procesado.eq(valor_corregido).fillna(False)
        )

    return pares_validos


# ============================================================
# VALIDACIÓN INTEGRAL POR BLOQUES
# ============================================================

def validar_contenido():

    lector_original = crear_lector(ARCHIVO_ORIGINAL)
    lector_procesado = crear_lector(ARCHIVO_PROCESADO)

    resumen = {
        "filas_originales": 0,
        "filas_procesadas": 0,
        "bloques_originales": 0,
        "bloques_procesados": 0,
        "bloques_comparados": 0,
        "filas_sin_correspondencia": 0,
        "filas_con_diferencias_no_autorizadas": 0,

        "diferencias_por_columna": {
            columna: 0
            for columna in COLUMNAS_ESPERADAS
        },

        "correcciones_geograficas_validas": {
            "provincia": 0,
            "distrito": 0,
        },

        "correcciones_geograficas_no_validas": {
            "provincia": 0,
            "distrito": 0,
        },

        "nulos_por_columna": {
            columna: 0
            for columna in COLUMNAS_ESPERADAS
        },

        "caracteres_reemplazo": {
            columna: 0
            for columna in COLUMNAS_CARACTERES_DANADOS
        },

        "edades_adultas_mayores_120": 0,
        "edades_negativas": 0,
        "semanas_fuera_de_rango": 0,
        "ubigeos_de_5_caracteres": 0,
        "localidad_preservada": True,
    }

    bloques = zip_longest(
        lector_original,
        lector_procesado,
        fillvalue=None,
    )

    for bloque_original, bloque_procesado in bloques:

        if bloque_original is not None:

            resumen["bloques_originales"] += 1
            resumen["filas_originales"] += len(
                bloque_original
            )

        if bloque_procesado is not None:

            resumen["bloques_procesados"] += 1
            resumen["filas_procesadas"] += len(
                bloque_procesado
            )

        # Detectar bloques que no tienen correspondencia.
        if (
            bloque_original is None
            or bloque_procesado is None
        ):

            bloque_restante = (
                bloque_original
                if bloque_original is not None
                else bloque_procesado
            )

            resumen["filas_sin_correspondencia"] += len(
                bloque_restante
            )

            continue

        resumen["bloques_comparados"] += 1

        bloque_original = bloque_original.reset_index(
            drop=True
        )

        bloque_procesado = bloque_procesado.reset_index(
            drop=True
        )

        cantidad_comparable = min(
            len(bloque_original),
            len(bloque_procesado),
        )

        original = bloque_original.iloc[
            :cantidad_comparable
        ]

        procesado = bloque_procesado.iloc[
            :cantidad_comparable
        ]

        diferencias_no_autorizadas = pd.Series(
            False,
            index=original.index,
        )

        # ----------------------------------------------------
        # Comparar todas las columnas
        # ----------------------------------------------------

        for columna in COLUMNAS_ESPERADAS:

            diferencias = obtener_diferencias(
                original[columna],
                procesado[columna],
            )

            cantidad_diferencias = int(
                diferencias.sum()
            )

            resumen["diferencias_por_columna"][columna] += (
                cantidad_diferencias
            )

            if columna in COLUMNAS_GEO_CORREGIDAS:

                pares_validos = (
                    obtener_pares_geograficos_validos(
                        columna,
                        original[columna],
                        procesado[columna],
                    )
                )

                correcciones_validas = (
                    diferencias & pares_validos
                )

                correcciones_no_validas = (
                    diferencias & ~pares_validos
                )

                resumen[
                    "correcciones_geograficas_validas"
                ][columna] += int(
                    correcciones_validas.sum()
                )

                resumen[
                    "correcciones_geograficas_no_validas"
                ][columna] += int(
                    correcciones_no_validas.sum()
                )

                diferencias_no_autorizadas |= (
                    correcciones_no_validas
                )

            else:

                diferencias_no_autorizadas |= diferencias

        resumen[
            "filas_con_diferencias_no_autorizadas"
        ] += int(
            diferencias_no_autorizadas.sum()
        )

        # ----------------------------------------------------
        # Verificar preservación de localidad
        # ----------------------------------------------------

        diferencias_localidad = obtener_diferencias(
            original["localidad"],
            procesado["localidad"],
        )

        if diferencias_localidad.any():
            resumen["localidad_preservada"] = False

        # ----------------------------------------------------
        # Contabilizar valores nulos
        # ----------------------------------------------------

        for columna in COLUMNAS_ESPERADAS:

            resumen["nulos_por_columna"][columna] += int(
                procesado[columna].isna().sum()
            )

        # ----------------------------------------------------
        # Buscar caracteres U+FFFD
        # ----------------------------------------------------

        for columna in COLUMNAS_CARACTERES_DANADOS:

            resumen["caracteres_reemplazo"][columna] += int(
                procesado[columna]
                .str.contains(
                    "\uFFFD",
                    regex=False,
                    na=False,
                )
                .sum()
            )

        # ----------------------------------------------------
        # Anomalías de edad
        # ----------------------------------------------------

        resumen["edades_adultas_mayores_120"] += int(
            (
                (procesado["tipo_edad"] == "A")
                & (procesado["edad"] > 120)
            ).sum()
        )

        resumen["edades_negativas"] += int(
            (procesado["edad"] < 0).sum()
        )

        # ----------------------------------------------------
        # Semanas epidemiológicas fuera de rango
        # ----------------------------------------------------

        resumen["semanas_fuera_de_rango"] += int(
            (
                (procesado["semana"] < 1)
                | (procesado["semana"] > 53)
            ).sum()
        )

        # ----------------------------------------------------
        # UBIGEO de cinco caracteres
        # ----------------------------------------------------

        resumen["ubigeos_de_5_caracteres"] += int(
            (
                procesado["ubigeo"].str.len() == 5
            ).sum()
        )

        # ----------------------------------------------------
        # Diferencia de filas dentro de los bloques
        # ----------------------------------------------------

        resumen["filas_sin_correspondencia"] += abs(
            len(bloque_original)
            - len(bloque_procesado)
        )

    return resumen


# ============================================================
# CONSTRUCCIÓN DEL INFORME
# ============================================================

def construir_informe(esquema, contenido):

    mismas_filas = (
        contenido["filas_originales"]
        == contenido["filas_procesadas"]
    )

    sin_filas_sin_correspondencia = (
        contenido["filas_sin_correspondencia"] == 0
    )

    sin_diferencias_no_autorizadas = (
        contenido[
            "filas_con_diferencias_no_autorizadas"
        ] == 0
    )

    sin_correcciones_geograficas_invalidas = (
        sum(
            contenido[
                "correcciones_geograficas_no_validas"
            ].values()
        ) == 0
    )

    resultado = {
        "mismas_filas": mismas_filas,

        "mismo_orden_columnas": (
            esquema["mismo_orden_columnas"]
        ),

        "columnas_esperadas": (
            esquema["columnas_esperadas"]
        ),

        "sin_filas_sin_correspondencia": (
            sin_filas_sin_correspondencia
        ),

        "sin_diferencias_no_autorizadas": (
            sin_diferencias_no_autorizadas
        ),

        "correcciones_geograficas_validas": (
            sin_correcciones_geograficas_invalidas
        ),

        "localidad_preservada": (
            contenido["localidad_preservada"]
        ),
    }

    return {
        "proyecto": "EPIDEMIA-DATA-AI",
        "etapa": "Validacion integral del dataset procesado",
        "resultado": resultado,
        "estructura": esquema,
        "contenido": contenido,
    }


# ============================================================
# GUARDAR INFORME JSON
# ============================================================

def guardar_informe(informe):

    ARCHIVO_REPORTE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        ARCHIVO_REPORTE,
        "w",
        encoding="utf-8",
    ) as archivo:

        json.dump(
            informe,
            archivo,
            ensure_ascii=False,
            indent=4,
        )


# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

def mostrar_resumen(informe):

    contenido = informe["contenido"]
    resultado = informe["resultado"]

    print("=" * 75)
    print("VALIDACION INTEGRAL DEL DATASET PROCESADO")
    print("=" * 75)

    print("\n1. ESTRUCTURA")
    print("-" * 75)

    print(
        f"Filas originales: "
        f"{contenido['filas_originales']:,}"
    )

    print(
        f"Filas procesadas: "
        f"{contenido['filas_procesadas']:,}"
    )

    print(
        f"Bloques originales: "
        f"{contenido['bloques_originales']}"
    )

    print(
        f"Bloques procesados: "
        f"{contenido['bloques_procesados']}"
    )

    print(
        f"Bloques comparados: "
        f"{contenido['bloques_comparados']}"
    )

    print(
        f"Filas sin correspondencia: "
        f"{contenido['filas_sin_correspondencia']:,}"
    )

    print("\n2. DIFERENCIAS POR COLUMNA")
    print("-" * 75)

    for columna, cantidad in (
        contenido["diferencias_por_columna"].items()
    ):

        print(
            f"{columna}: {cantidad:,}"
        )

    print("\n3. CORRECCIONES GEOGRÁFICAS")
    print("-" * 75)

    for columna, cantidad in (
        contenido[
            "correcciones_geograficas_validas"
        ].items()
    ):

        print(
            f"{columna} válidas: {cantidad:,}"
        )

    for columna, cantidad in (
        contenido[
            "correcciones_geograficas_no_validas"
        ].items()
    ):

        print(
            f"{columna} no válidas: {cantidad:,}"
        )

    print(
        "\nFilas con diferencias no autorizadas: "
        f"{contenido['filas_con_diferencias_no_autorizadas']:,}"
    )

    print(
        "Localidad preservada: "
        f"{contenido['localidad_preservada']}"
    )

    print("\n4. VALORES NULOS")
    print("-" * 75)

    for columna, cantidad in (
        contenido["nulos_por_columna"].items()
    ):

        print(
            f"{columna}: {cantidad:,}"
        )

    print("\n5. CARACTERES DE REEMPLAZO RESTANTES")
    print("-" * 75)

    for columna, cantidad in (
        contenido["caracteres_reemplazo"].items()
    ):

        print(
            f"{columna}: {cantidad:,}"
        )

    print("\n6. ANOMALÍAS Y CÓDIGOS")
    print("-" * 75)

    print(
        "Edades adultas mayores de 120: "
        f"{contenido['edades_adultas_mayores_120']:,}"
    )

    print(
        "Edades negativas: "
        f"{contenido['edades_negativas']:,}"
    )

    print(
        "Semanas fuera de rango: "
        f"{contenido['semanas_fuera_de_rango']:,}"
    )

    print(
        "UBIGEO de cinco caracteres: "
        f"{contenido['ubigeos_de_5_caracteres']:,}"
    )

    print("\n7. RESULTADO DE LA VALIDACIÓN")
    print("-" * 75)

    for criterio, valor in resultado.items():

        estado = (
            "CORRECTO"
            if valor
            else "REVISAR"
        )

        print(
            f"{criterio}: {estado}"
        )

    print("\nInforme guardado en:")
    print(ARCHIVO_REPORTE)

    print("=" * 75)


# ============================================================
# EJECUCIÓN PRINCIPAL
# ============================================================

def main():

    print("=" * 75)
    print("INICIANDO VALIDACIÓN DEL DATASET PROCESADO")
    print("=" * 75)

    validar_archivos()

    print("\n1. Validando estructura...")

    esquema = validar_esquema()

    print("Estructura verificada.")

    print("\n2. Comparando los archivos por bloques...")

    print(
        f"Tamaño de bloque: {TAMANO_BLOQUE:,} registros"
    )

    contenido = validar_contenido()

    print("\n3. Construyendo informe...")

    informe = construir_informe(
        esquema,
        contenido,
    )

    guardar_informe(informe)

    mostrar_resumen(informe)


if __name__ == "__main__":
    main()

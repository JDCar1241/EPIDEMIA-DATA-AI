
from pathlib import Path
from itertools import zip_longest
import hashlib
import json
import pandas as pd


# ============================================================
# 1. CONFIGURACIÓN
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ENTRADA = (
    BASE_DIR
    / "data"
    / "processed"
    / "dengue_geografia_limpia.csv"
)

ARCHIVO_SALIDA = (
    BASE_DIR
    / "data"
    / "processed"
    / "dengue_limpio.csv"
)

ARCHIVO_TEMPORAL = ARCHIVO_SALIDA.with_suffix(".csv.tmp")

CARPETA_REPORTES = BASE_DIR / "data" / "reports"

ARCHIVO_REPORTE = (
    CARPETA_REPORTES
    / "resumen_dataset_limpio.json"
)

ARCHIVO_REPORTE_TEMPORAL = (
    ARCHIVO_REPORTE.with_suffix(".json.tmp")
)

TAMANO_BLOQUE = 100_000

REGISTROS_ESPERADOS = 1_065_274

COLUMNAS = [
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
    "sexo"
]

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
    "sexo"
]

COLUMNAS_NUMERICAS = [
    "ano",
    "semana",
    "edad"
]

TIPOS_DATOS = {
    columna: "string"
    for columna in COLUMNAS_TEXTO
}

TIPOS_DATOS.update({
    columna: "int64"
    for columna in COLUMNAS_NUMERICAS
})


# ============================================================
# 2. FUNCIONES DE APOYO
# ============================================================

def calcular_sha256(ruta):
    """Calcula el SHA-256 de un archivo."""

    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:
        for bloque in iter(
            lambda: archivo.read(1024 * 1024),
            b""
        ):
            sha256.update(bloque)

    return sha256.hexdigest().upper()


def validar_entrada():
    """
    Comprueba los archivos necesarios y evita
    sobrescribir archivos finales existentes.
    """

    if not ARCHIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"No existe el archivo de entrada: {ARCHIVO_ENTRADA}"
        )

    if ARCHIVO_SALIDA.exists():
        raise FileExistsError(
            f"El dataset final ya existe: {ARCHIVO_SALIDA}. "
            "No se sobrescribirá automáticamente."
        )

    if ARCHIVO_REPORTE.exists():
        raise FileExistsError(
            f"El reporte final ya existe: {ARCHIVO_REPORTE}. "
            "No se sobrescribirá automáticamente."
        )

    if ARCHIVO_TEMPORAL.exists():
        ARCHIVO_TEMPORAL.unlink()

    if ARCHIVO_REPORTE_TEMPORAL.exists():
        ARCHIVO_REPORTE_TEMPORAL.unlink()

    print("Archivo de entrada encontrado.")
    print("El archivo de entrada permanecerá intacto.")
    print("No existen archivos finales que puedan sobrescribirse.")


def leer_bloques(ruta):
    """Lee el CSV por bloques y conserva los tipos de datos."""

    return pd.read_csv(
        ruta,
        encoding="utf-8-sig",
        sep=",",
        dtype=TIPOS_DATOS,
        chunksize=TAMANO_BLOQUE,
        low_memory=False
    )


# ============================================================
# 3. GENERACIÓN DEL DATASET
# ============================================================

def generar_dataset():
    """
    Genera el CSV final sin eliminar ni modificar registros.
    """

    print("\n[1] Generando dataset final...")

    total_registros = 0
    total_bloques = 0

    nulos = pd.Series(
        0,
        index=COLUMNAS,
        dtype="int64"
    )

    categorias = {
        "enfermedad": {},
        "diagnostic": {},
        "tipo_dx": {},
        "tipo_edad": {},
        "sexo": {}
    }

    for bloque in leer_bloques(ARCHIVO_ENTRADA):

        if list(bloque.columns) != COLUMNAS:
            raise ValueError(
                "La estructura de columnas no coincide "
                "con las columnas esperadas."
            )

        if bloque.empty:
            continue

        # Contabilizar valores nulos.
        nulos += bloque.isna().sum()

        # Contabilizar categorías epidemiológicas.
        for columna in categorias:

            conteos = bloque[columna].value_counts(
                dropna=False
            )

            for valor, cantidad in conteos.items():

                clave = (
                    "<NULO>"
                    if pd.isna(valor)
                    else str(valor)
                )

                categorias[columna][clave] = (
                    categorias[columna].get(clave, 0)
                    + int(cantidad)
                )

        # Exportar el bloque.
        bloque.to_csv(
            ARCHIVO_TEMPORAL,
            mode="w" if total_bloques == 0 else "a",
            header=(total_bloques == 0),
            index=False,
            encoding="utf-8",
            lineterminator="\n"
        )

        total_registros += len(bloque)
        total_bloques += 1

        print(
            f"Bloque {total_bloques}: "
            f"{total_registros:,} registros procesados"
        )

    if total_registros != REGISTROS_ESPERADOS:
        raise ValueError(
            f"Cantidad inesperada de registros: "
            f"{total_registros:,}. "
            f"Se esperaban {REGISTROS_ESPERADOS:,}."
        )

    if total_bloques == 0:
        raise ValueError(
            "No se generaron bloques de datos."
        )

    print("\nGeneración temporal finalizada.")

    return {
        "registros": total_registros,
        "bloques": total_bloques,
        "nulos": {
            columna: int(cantidad)
            for columna, cantidad in nulos.items()
        },
        "categorias": categorias
    }


# ============================================================
# 4. VALIDACIÓN DEL CONTENIDO
# ============================================================

def validar_contenido():
    """
    Compara entrada y salida bloque por bloque.

    Comprueba que los valores, el orden de los registros
    y la estructura se hayan conservado.
    """

    print("\n[2] Comparando entrada y salida temporal...")

    registros_comparados = 0

    entrada_iter = leer_bloques(ARCHIVO_ENTRADA)
    salida_iter = leer_bloques(ARCHIVO_TEMPORAL)

    for numero_bloque, pares in enumerate(
        zip_longest(entrada_iter, salida_iter),
        start=1
    ):

        entrada, salida = pares

        if entrada is None or salida is None:
            raise ValueError(
                "La cantidad de bloques entre entrada "
                "y salida no coincide."
            )

        if list(entrada.columns) != COLUMNAS:
            raise ValueError(
                f"Columnas incorrectas en entrada, "
                f"bloque {numero_bloque}."
            )

        if list(salida.columns) != COLUMNAS:
            raise ValueError(
                f"Columnas incorrectas en salida, "
                f"bloque {numero_bloque}."
            )

        entrada_texto = entrada.astype("string")
        salida_texto = salida.astype("string")

        if not entrada_texto.equals(salida_texto):
            raise ValueError(
                f"Se detectaron diferencias en el bloque "
                f"{numero_bloque}."
            )

        registros_comparados += len(entrada)

    if registros_comparados != REGISTROS_ESPERADOS:
        raise ValueError(
            f"Cantidad de registros comparados incorrecta: "
            f"{registros_comparados:,}."
        )

    print(
        "Valores y orden conservados: "
        f"{registros_comparados:,} registros comparados."
    )

    return registros_comparados


# ============================================================
# 5. GENERACIÓN DEL REPORTE
# ============================================================

def guardar_reporte(
    resumen,
    registros_comparados,
    hash_entrada,
    hash_salida
):
    """Genera el reporte antes de publicar el dataset."""

    reporte = {

        "archivo_entrada": ARCHIVO_ENTRADA.name,

        "archivo_salida": ARCHIVO_SALIDA.name,

        "registros": resumen["registros"],

        "total_columnas": len(COLUMNAS),

        "columnas": COLUMNAS,

        "bloques_procesados": resumen["bloques"],

        "registros_comparados": registros_comparados,

        "valores_y_orden_conservados": True,

        "codificacion_salida": "UTF-8 sin BOM",

        "valores_nulos": resumen["nulos"],

        "categorias": resumen["categorias"],

        "transformaciones": [
            "Serialización del CSV en UTF-8 sin BOM.",
            "Conservación del orden de los registros.",
            "Conservación de las 15 columnas.",
            "Conservación de los valores nulos.",
            "Conservación de las categorías epidemiológicas.",
            "Conservación de los códigos geográficos."
        ],

        "registros_eliminados": 0,

        "valores_imputados": 0,

        "duplicados_eliminados": 0,

        "hash_sha256_entrada": hash_entrada,

        "hash_sha256_salida": hash_salida
    }

    CARPETA_REPORTES.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ARCHIVO_REPORTE_TEMPORAL,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            reporte,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    print("Reporte temporal preparado correctamente.")


# ============================================================
# 6. PUBLICACIÓN DE ARCHIVOS
# ============================================================

def publicar_archivos():
    """
    Publica el CSV y el reporte después de completar
    la generación y las validaciones.

    Si falla la publicación del reporte después de publicar
    el CSV, intenta retirar el CSV creado en esta ejecución.
    """

    print("\n[3] Publicando archivos validados...")

    # Segunda comprobación para evitar sobrescrituras.
    if ARCHIVO_SALIDA.exists():
        raise FileExistsError(
            "El dataset final apareció durante el proceso. "
            "No se sobrescribirá."
        )

    if ARCHIVO_REPORTE.exists():
        raise FileExistsError(
            "El reporte final apareció durante el proceso. "
            "No se sobrescribirá."
        )

    # Comprobar que los temporales estén disponibles.
    if not ARCHIVO_TEMPORAL.exists():
        raise FileNotFoundError(
            "No se encontró el CSV temporal validado."
        )

    if not ARCHIVO_REPORTE_TEMPORAL.exists():
        raise FileNotFoundError(
            "No se encontró el reporte temporal."
        )

    # Publicar el CSV.
    ARCHIVO_TEMPORAL.replace(ARCHIVO_SALIDA)

    try:
        # Publicar el reporte.
        ARCHIVO_REPORTE_TEMPORAL.replace(
            ARCHIVO_REPORTE
        )

    except Exception:
        # Retirar el CSV creado por esta ejecución
        # si la publicación del reporte falla.
        if ARCHIVO_SALIDA.exists():
            ARCHIVO_SALIDA.unlink()

        raise

    print("Dataset final publicado.")
    print("Reporte final publicado.")


# ============================================================
# 7. PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 70)
    print("GENERACIÓN DEL DATASET LIMPIO DE DENGUE")
    print("=" * 70)

    validar_entrada()

    try:

        # Generar dataset temporal.
        resumen = generar_dataset()

        # Comparar entrada y salida.
        registros_comparados = validar_contenido()

        # Calcular hashes antes de mover el archivo temporal.
        print("\n[3] Calculando integridad de archivos...")

        hash_entrada = calcular_sha256(
            ARCHIVO_ENTRADA
        )

        hash_salida = calcular_sha256(
            ARCHIVO_TEMPORAL
        )

        print("SHA-256 de entrada:", hash_entrada)
        print("SHA-256 de salida:", hash_salida)

        # Preparar reporte antes de publicar.
        guardar_reporte(
            resumen,
            registros_comparados,
            hash_entrada,
            hash_salida
        )

        # Publicar ambos archivos.
        publicar_archivos()

        # Resumen final.
        print("\n" + "=" * 70)
        print("PROCESO FINALIZADO CORRECTAMENTE")
        print("=" * 70)

        print(
            f"Registros: {resumen['registros']:,}"
        )

        print(
            f"Columnas: {len(COLUMNAS)}"
        )

        print(
            f"Bloques: {resumen['bloques']}"
        )

        print(
            f"Registros comparados: {registros_comparados:,}"
        )

        print("\nDataset generado:")
        print(ARCHIVO_SALIDA)

        print("\nReporte generado:")
        print(ARCHIVO_REPORTE)

        print("\nRegistros eliminados: 0")
        print("Valores imputados: 0")
        print("Duplicados eliminados: 0")

        print("\nEl archivo de entrada permanece intacto.")

    except Exception:

        if ARCHIVO_TEMPORAL.exists():
            ARCHIVO_TEMPORAL.unlink()

        if ARCHIVO_REPORTE_TEMPORAL.exists():
            ARCHIVO_REPORTE_TEMPORAL.unlink()

        raise


if __name__ == "__main__":
    main()

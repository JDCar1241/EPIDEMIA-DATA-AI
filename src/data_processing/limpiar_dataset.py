
from pathlib import Path
import pandas as pd
import hashlib
import json


# ============================================================
# 1. CONFIGURACIÓN
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ORIGINAL = (
    BASE_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

CARPETA_REPORTES = BASE_DIR / "data" / "reports"

REPORTE_JSON = (
    CARPETA_REPORTES / "informe_limpieza_preliminar.json"
)

REPORTE_EDADES = (
    CARPETA_REPORTES / "edades_para_revision_limpieza.csv"
)

REPORTE_CARACTERES = (
    CARPETA_REPORTES / "nombres_geograficos_con_caracter_danado.csv"
)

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

COLUMNAS_ESPERADAS = (
    COLUMNAS_TEXTO + COLUMNAS_NUMERICAS
)

COLUMNAS_GEOGRAFICAS = [
    "provincia",
    "distrito",
    "localidad"
]

CARACTER_DANADO = "\uFFFD"


# ============================================================
# 2. FUNCIONES GENERALES
# ============================================================

def calcular_sha256(ruta):
    """Calcula el hash SHA-256 del archivo original."""

    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:
        for bloque in iter(
            lambda: archivo.read(1024 * 1024), b""
        ):
            sha256.update(bloque)

    return sha256.hexdigest().upper()


def cargar_dataset():
    """Carga el dataset conservando los códigos como texto."""

    tipos = {
        columna: "string"
        for columna in COLUMNAS_TEXTO
    }

    tipos.update({
        columna: "int64"
        for columna in COLUMNAS_NUMERICAS
    })

    df = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        sep=",",
        dtype=tipos,
        low_memory=False
    )

    return df


def validar_columnas(df):
    """Comprueba la estructura del dataset."""

    faltantes = [
        columna
        for columna in COLUMNAS_ESPERADAS
        if columna not in df.columns
    ]

    adicionales = [
        columna
        for columna in df.columns
        if columna not in COLUMNAS_ESPERADAS
    ]

    if faltantes or adicionales:
        raise ValueError(
            f"Columnas faltantes: {faltantes}. "
            f"Columnas adicionales: {adicionales}."
        )

    if len(df.columns) != len(COLUMNAS_ESPERADAS):
        raise ValueError(
            "La cantidad de columnas no coincide "
            "con la estructura esperada."
        )


# ============================================================
# 3. ANÁLISIS DE EDADES
# ============================================================

def analizar_edades(df):
    """
    Identifica edades negativas y edades mayores de 120
    cuando tipo_edad es A (años).

    fila_dataset representa la posición de la fila
    en el archivo original, contando desde 1 e incluyendo
    la fila del encabezado.
    """

    mascara_negativas = df["edad"] < 0

    mascara_mayores_120 = (
        (df["tipo_edad"] == "A")
        & (df["edad"] > 120)
    )

    mascara_revision = (
        mascara_negativas | mascara_mayores_120
    )

    registros = df.loc[mascara_revision].copy()

    registros.insert(
        0,
        "fila_dataset",
        registros.index + 2
    )

    resultado = {
        "edades_negativas": int(
            mascara_negativas.sum()
        ),

        "edades_adultas_mayores_120": int(
            mascara_mayores_120.sum()
        ),

        "total_registros_para_revision": int(
            len(registros)
        )
    }

    return registros, resultado


# ============================================================
# 4. ANÁLISIS DE CARACTERES DAÑADOS
# ============================================================

def analizar_caracteres_geograficos(df):
    """
    Identifica el carácter de reemplazo Unicode U+FFFD
    en provincia, distrito y localidad.
    """

    mascaras = {}

    for columna in COLUMNAS_GEOGRAFICAS:

        mascaras[columna] = df[columna].str.contains(
            CARACTER_DANADO,
            regex=False,
            na=False
        )

    mascara_general = pd.Series(
        False,
        index=df.index
    )

    for mascara in mascaras.values():
        mascara_general |= mascara

    registros = df.loc[mascara_general].copy()

    registros.insert(
        0,
        "fila_dataset",
        registros.index + 2
    )

    cantidades = {
        columna: int(mascara.sum())
        for columna, mascara in mascaras.items()
    }

    return registros, cantidades


# ============================================================
# 5. CONSTRUCCIÓN DEL INFORME
# ============================================================

def construir_informe(
    df,
    hash_original,
    resultado_edades,
    resultado_caracteres
):
    """Construye el informe de calidad preliminar."""

    informe = {
        "archivo_original": ARCHIVO_ORIGINAL.name,

        "sha256_original": hash_original,

        "total_registros": int(len(df)),

        "total_columnas": int(len(df.columns)),

        "periodo": {
            "ano_minimo": int(df["ano"].min()),
            "ano_maximo": int(df["ano"].max())
        },

        "valores_nulos": {
            columna: int(cantidad)
            for columna, cantidad in
            df.isna().sum().items()
        },

        "duplicados": {
            "copias_adicionales": int(
                df.duplicated(keep="first").sum()
            ),

            "filas_en_grupos_duplicados": int(
                df.duplicated(keep=False).sum()
            )
        },

        "edades": resultado_edades,

        "caracteres_geograficos_danados": (
            resultado_caracteres
        ),

        "tratamiento": {
            "dataset_original_modificado": False,
            "registros_eliminados": 0,
            "valores_corregidos": 0,
            "dataset_procesado_generado": False
        }
    }

    return informe


# ============================================================
# 6. EXPORTACIÓN DE REPORTES
# ============================================================

def guardar_reportes(
    informe,
    registros_edades,
    registros_caracteres
):
    """Guarda los reportes sin alterar el dataset original."""

    with open(
        REPORTE_JSON,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            informe,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    registros_edades.to_csv(
        REPORTE_EDADES,
        index=False,
        encoding="utf-8-sig"
    )

    registros_caracteres.to_csv(
        REPORTE_CARACTERES,
        index=False,
        encoding="utf-8-sig"
    )


# ============================================================
# 7. MOSTRAR RESULTADOS
# ============================================================

def mostrar_resumen(informe):

    print("\n" + "=" * 70)
    print("RESULTADOS DE LA AUDITORÍA PRELIMINAR")
    print("=" * 70)

    print(
        f"Registros: {informe['total_registros']:,}"
    )

    print(
        f"Columnas: {informe['total_columnas']}"
    )

    print(
        f"Periodo: "
        f"{informe['periodo']['ano_minimo']} - "
        f"{informe['periodo']['ano_maximo']}"
    )

    print("\nDUPLICADOS")

    for nombre, valor in informe["duplicados"].items():
        print(f"{nombre}: {valor:,}")

    print("\nEDADES")

    for nombre, valor in informe["edades"].items():
        print(f"{nombre}: {valor:,}")

    print("\nCARACTERES GEOGRÁFICOS DAÑADOS")

    for nombre, valor in informe[
        "caracteres_geograficos_danados"
    ].items():

        print(f"{nombre}: {valor:,}")

    print("\nVALORES NULOS")

    for columna, cantidad in informe[
        "valores_nulos"
    ].items():

        print(f"{columna}: {cantidad:,}")


# ============================================================
# 8. PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 70)
    print("LIMPIEZA PRELIMINAR DEL DATASET DE DENGUE")
    print("=" * 70)

    if not ARCHIVO_ORIGINAL.exists():

        raise FileNotFoundError(
            f"No se encontró el archivo: {ARCHIVO_ORIGINAL}"
        )

    CARPETA_REPORTES.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n[1] Calculando integridad del archivo...")

    hash_original = calcular_sha256(
        ARCHIVO_ORIGINAL
    )

    print("SHA-256:", hash_original)

    print("\n[2] Cargando dataset...")

    df = cargar_dataset()

    print("Dataset cargado correctamente.")

    print("\n[3] Validando estructura...")

    validar_columnas(df)

    print("Estructura validada correctamente.")

    print("\n[4] Analizando edades...")

    registros_edades, resultado_edades = analizar_edades(df)

    print(
        "Registros de edades para revisión:",
        len(registros_edades)
    )

    print("\n[5] Analizando caracteres geográficos...")

    (
        registros_caracteres,
        resultado_caracteres
    ) = analizar_caracteres_geograficos(df)

    print(
        "Registros con caracteres dañados:",
        len(registros_caracteres)
    )

    print("\n[6] Construyendo informe...")

    informe = construir_informe(
        df,
        hash_original,
        resultado_edades,
        resultado_caracteres
    )

    print("\n[7] Guardando reportes...")

    guardar_reportes(
        informe,
        registros_edades,
        registros_caracteres
    )

    mostrar_resumen(informe)

    print("\n" + "=" * 70)
    print("REPORTES GENERADOS")
    print("=" * 70)

    print(REPORTE_JSON)
    print(REPORTE_EDADES)
    print(REPORTE_CARACTERES)

    print("\nNo se eliminaron registros.")
    print("No se corrigieron valores.")
    print("El dataset original permanece intacto.")

    print("\nProceso finalizado correctamente.")


if __name__ == "__main__":
    main()

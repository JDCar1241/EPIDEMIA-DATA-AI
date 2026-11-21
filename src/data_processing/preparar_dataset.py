
from pathlib import Path
import pandas as pd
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

CARPETA_REPORTES = BASE_DIR / "data" / "reports"

ARCHIVO_REPORTE = (
    CARPETA_REPORTES / "diagnostico_preparacion.json"
)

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


# ============================================================
# FUNCIONES
# ============================================================

def calcular_sha256(ruta):
    """
    Calcula el hash SHA-256 del archivo original.
    Permite verificar su integridad.
    """

    sha256 = hashlib.sha256()

    with open(ruta, "rb") as archivo:
        for bloque in iter(
            lambda: archivo.read(1024 * 1024), b""
        ):
            sha256.update(bloque)

    return sha256.hexdigest().upper()


def validar_columnas(df):
    """
    Comprueba que el dataset tenga las columnas esperadas.
    No modifica la estructura original.
    """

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

    if faltantes:
        raise ValueError(
            f"Faltan columnas obligatorias: {faltantes}"
        )

    if adicionales:
        print(
            "\nAdvertencia: columnas adicionales:",
            adicionales
        )

    if len(df.columns) != len(COLUMNAS_ESPERADAS):
        print(
            "\nAdvertencia: la cantidad de columnas "
            "no coincide con la estructura esperada."
        )

    return True


def construir_diagnostico(df, hash_original):
    """
    Genera indicadores de calidad del dataset.
    No elimina, corrige ni transforma registros.
    """

    # Identificar edades adultas mayores de 120
    edades_adultas_anomalas = (
        (df["tipo_edad"] == "A")
        & (df["edad"] > 120)
    )

    diagnostico = {

        "archivo": ARCHIVO_ORIGINAL.name,

        "sha256": hash_original,

        "total_registros": int(len(df)),

        "total_columnas": int(len(df.columns)),

        "columnas": list(df.columns),

        "tipos_datos": {
            columna: str(tipo)
            for columna, tipo in df.dtypes.items()
        },

        "valores_nulos": {
            columna: int(cantidad)
            for columna, cantidad in df.isna().sum().items()
        },

        "memoria_mb": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2),
            2
        ),

        "periodo": {
            "ano_minimo": int(df["ano"].min()),
            "ano_maximo": int(df["ano"].max())
        },

        "validaciones": {

            "columnas_obligatorias_presentes": True,

            "edades_negativas": int(
                (df["edad"] < 0).sum()
            ),

            "edades_adultas_mayores_120": int(
                edades_adultas_anomalas.sum()
            ),

            "semanas_menores_1": int(
                (df["semana"] < 1).sum()
            ),

            "semanas_mayores_53": int(
                (df["semana"] > 53).sum()
            ),

            "duplicados_exactos": int(
                df.duplicated(keep="first").sum()
            )
        }
    }

    return diagnostico


def guardar_reporte(diagnostico):
    """
    Guarda el diagnóstico en formato JSON.
    """

    with open(
        ARCHIVO_REPORTE,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            diagnostico,
            archivo,
            ensure_ascii=False,
            indent=4
        )


def mostrar_resumen(diagnostico):
    """
    Muestra los resultados del diagnóstico en consola.
    """

    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)

    print(
        f"Registros: {diagnostico['total_registros']:,}"
    )

    print(
        f"Columnas: {diagnostico['total_columnas']}"
    )

    print(
        f"Periodo: "
        f"{diagnostico['periodo']['ano_minimo']} - "
        f"{diagnostico['periodo']['ano_maximo']}"
    )

    print("\nVALIDACIONES")

    for nombre, valor in diagnostico["validaciones"].items():

        if isinstance(valor, bool):
            resultado = "Sí" if valor else "No"
        else:
            resultado = f"{valor:,}"

        print(f"{nombre}: {resultado}")

    print("\nVALORES NULOS")

    for columna, cantidad in diagnostico["valores_nulos"].items():
        print(f"{columna}: {cantidad:,}")


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 70)
    print("DIAGNÓSTICO Y VALIDACIÓN DEL DATASET DE DENGUE")
    print("=" * 70)

    # Verificar existencia del dataset
    if not ARCHIVO_ORIGINAL.exists():
        raise FileNotFoundError(
            f"No se encontró el dataset: {ARCHIVO_ORIGINAL}"
        )

    # Crear carpeta de reportes si no existe
    CARPETA_REPORTES.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # 1. CALCULAR INTEGRIDAD
    # --------------------------------------------------------

    print("\n[1] Calculando integridad del archivo...")

    hash_original = calcular_sha256(
        ARCHIVO_ORIGINAL
    )

    print("SHA-256:", hash_original)

    # --------------------------------------------------------
    # 2. CARGAR DATASET
    # --------------------------------------------------------

    print("\n[2] Cargando dataset...")

    tipos = {
        columna: "string"
        for columna in COLUMNAS_TEXTO
    }

    tipos.update({
        "ano": "int64",
        "semana": "int64",
        "edad": "int64"
    })

    df = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        sep=",",
        dtype=tipos,
        low_memory=False
    )

    print("Dataset cargado correctamente.")

    # --------------------------------------------------------
    # 3. VALIDAR ESTRUCTURA
    # --------------------------------------------------------

    print("\n[3] Validando estructura...")

    validar_columnas(df)

    print("Columnas obligatorias verificadas.")

    # --------------------------------------------------------
    # 4. CONSTRUIR DIAGNÓSTICO
    # --------------------------------------------------------

    print("\n[4] Construyendo diagnóstico...")

    diagnostico = construir_diagnostico(
        df,
        hash_original
    )

    # Mostrar resultados
    mostrar_resumen(diagnostico)

    # --------------------------------------------------------
    # 5. GUARDAR REPORTE
    # --------------------------------------------------------

    guardar_reporte(diagnostico)

    print("\n[5] Reporte generado:")
    print(ARCHIVO_REPORTE)

    # --------------------------------------------------------
    # 6. FINALIZACIÓN
    # --------------------------------------------------------

    print("\nDataset original sin modificaciones.")
    print("No se eliminaron ni corrigieron registros.")

    print("\nProceso finalizado correctamente.")


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    main()

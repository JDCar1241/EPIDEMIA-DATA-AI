
from pathlib import Path
import pandas as pd


# ============================================================
# CONFIGURACIÓN
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"

ARCHIVO_GRUPOS = (
    REPORT_DIR / "grupos_duplicados_frecuentes.csv"
)

ARCHIVO_DISTRIBUCION = (
    REPORT_DIR / "distribucion_duplicados.csv"
)


# ============================================================
# FUNCIONES
# ============================================================

def cargar_dataset():
    """
    Carga el dataset original sin modificarlo.
    """

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el dataset: {CSV_PATH}"
        )

    print("Cargando dataset original...")

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        sep=",",
        low_memory=False
    )

    print("Dataset cargado correctamente.")

    return df


def analizar_duplicados(df):
    """
    Identifica grupos de filas completamente idénticas,
    considerando todas las columnas del dataset.
    """

    print("\nANÁLISIS DE DUPLICADOS EXACTOS")
    print("=" * 65)

    columnas = list(df.columns)

    # Identificar todas las filas pertenecientes
    # a grupos de duplicados exactos.
    mascara_duplicados = df.duplicated(
        subset=columnas,
        keep=False
    )

    filas_duplicadas = df.loc[
        mascara_duplicados
    ].copy()

    # Agrupar filas idénticas y contar repeticiones.
    grupos = (
        filas_duplicadas
        .groupby(
            columnas,
            dropna=False,
            sort=False
        )
        .size()
        .reset_index(name="repeticiones")
        .sort_values(
            "repeticiones",
            ascending=False
        )
        .reset_index(drop=True)
    )

    # Calcular indicadores.
    total_registros = len(df)

    filas_en_grupos = len(filas_duplicadas)

    cantidad_grupos = len(grupos)

    copias_adicionales = int(
        (grupos["repeticiones"] - 1).sum()
    ) if not grupos.empty else 0

    # Mostrar resumen.
    print(f"Total de registros: {total_registros:,}")

    print(
        "Filas pertenecientes a grupos duplicados:",
        f"{filas_en_grupos:,}"
    )

    print(
        "Cantidad de grupos duplicados:",
        f"{cantidad_grupos:,}"
    )

    print(
        "Copias adicionales:",
        f"{copias_adicionales:,}"
    )

    # Evitar errores si no existen duplicados.
    if grupos.empty:
        print("\nNo se encontraron duplicados exactos.")

        distribucion = pd.DataFrame(
            columns=[
                "cantidad_repeticiones",
                "cantidad_grupos"
            ]
        )

        return grupos, distribucion

    print(
        "\nMayor número de repeticiones de una misma fila:",
        int(grupos["repeticiones"].max())
    )

    # Distribución del tamaño de los grupos.
    distribucion = (
        grupos["repeticiones"]
        .value_counts()
        .sort_index()
        .rename_axis("cantidad_repeticiones")
        .reset_index(name="cantidad_grupos")
    )

    print("\nDistribución del tamaño de los grupos:")

    print(
        distribucion.to_string(index=False)
    )

    # Mostrar los 20 grupos más repetidos.
    columnas_resumen = [
        columna
        for columna in [
            "ano",
            "semana",
            "departamento",
            "provincia",
            "distrito",
            "enfermedad",
            "diagnostic",
            "tipo_dx",
            "repeticiones"
        ]
        if columna in grupos.columns
    ]

    print("\n20 grupos más repetidos:")

    print(
        grupos.head(20)[columnas_resumen].to_string(
            index=False
        )
    )

    return grupos, distribucion


def guardar_informes(grupos, distribucion):
    """
    Guarda los resultados del análisis en archivos CSV.
    No modifica el dataset original.
    """

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    grupos.head(100).to_csv(
        ARCHIVO_GRUPOS,
        index=False,
        encoding="utf-8-sig"
    )

    distribucion.to_csv(
        ARCHIVO_DISTRIBUCION,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nINFORMES GENERADOS")
    print("=" * 65)

    print(ARCHIVO_GRUPOS)

    print(ARCHIVO_DISTRIBUCION)


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 65)
    print("AUDITORÍA DE DUPLICADOS DEL DATASET DE DENGUE")
    print("=" * 65)

    # 1. Cargar dataset.
    df = cargar_dataset()

    # 2. Analizar duplicados.
    grupos, distribucion = analizar_duplicados(df)

    # 3. Guardar informes.
    guardar_informes(
        grupos,
        distribucion
    )

    # 4. Confirmar que no se modificaron registros.
    print("\n" + "=" * 65)
    print("PROCESO FINALIZADO")
    print("=" * 65)

    print("Dataset original sin modificaciones.")

    print("No se eliminaron registros.")

    print("No se corrigieron valores.")

    print("Análisis de duplicados completado.")


# ============================================================
# EJECUCIÓN
# ============================================================

if __name__ == "__main__":
    main()

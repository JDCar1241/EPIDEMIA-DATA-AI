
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

ARCHIVO_COMPLETO = (
    REPORT_DIR / "impacto_duplicados_por_provincia_distrito.csv"
)

ARCHIVO_PRIORITARIO = (
    REPORT_DIR / "duplicados_zonas_prioritarias.csv"
)

ZONAS_PRIORITARIAS = [
    (2011, "LORETO"),
    (2023, "PIURA"),
    (2023, "LAMBAYEQUE"),
    (2023, "LA LIBERTAD"),
    (2024, "LIMA"),
    (2024, "LA LIBERTAD"),
]


# ============================================================
# CARGAR DATASET
# ============================================================

def cargar_dataset():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el dataset: {CSV_PATH}"
        )

    print("Cargando dataset original...")

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        low_memory=False
    )

    columnas_requeridas = [
        "ano",
        "departamento",
        "provincia",
        "distrito"
    ]

    for columna in columnas_requeridas:
        if columna not in df.columns:
            raise ValueError(
                f"Falta la columna: {columna}"
            )

    print(f"Registros cargados: {len(df):,}")

    return df


# ============================================================
# ANALIZAR DUPLICADOS
# ============================================================

def analizar_duplicados(df):

    print("\nIDENTIFICANDO DUPLICADOS EXACTOS")
    print("=" * 75)

    columnas = list(df.columns)

    grupos = (
        df.groupby(
            columnas,
            dropna=False,
            sort=False
        )
        .size()
        .reset_index(name="repeticiones")
    )

    grupos = grupos[
        grupos["repeticiones"] > 1
    ].copy()

    grupos["copias_adicionales"] = (
        grupos["repeticiones"] - 1
    )

    print(
        "Grupos duplicados:",
        f"{len(grupos):,}"
    )

    # Agrupar por año, departamento, provincia y distrito.
    resumen = (
        grupos.groupby(
            [
                "ano",
                "departamento",
                "provincia",
                "distrito"
            ],
            dropna=False
        )
        .agg(
            grupos_duplicados=(
                "repeticiones",
                "size"
            ),
            filas_en_grupos=(
                "repeticiones",
                "sum"
            ),
            copias_adicionales=(
                "copias_adicionales",
                "sum"
            )
        )
        .reset_index()
    )

    # Contabilizar registros originales por zona.
    totales = (
        df.groupby(
            [
                "ano",
                "departamento",
                "provincia",
                "distrito"
            ],
            dropna=False
        )
        .size()
        .reset_index(
            name="registros_originales"
        )
    )

    resumen = resumen.merge(
        totales,
        on=[
            "ano",
            "departamento",
            "provincia",
            "distrito"
        ],
        how="right"
    )

    columnas_numericas = [
        "grupos_duplicados",
        "filas_en_grupos",
        "copias_adicionales"
    ]

    resumen[columnas_numericas] = (
        resumen[columnas_numericas]
        .fillna(0)
        .astype("int64")
    )

    resumen["porcentaje_copias"] = (
        resumen["copias_adicionales"]
        / resumen["registros_originales"]
        * 100
    ).round(2)

    resumen = resumen.sort_values(
        ["ano", "copias_adicionales"],
        ascending=[True, False]
    ).reset_index(drop=True)

    return resumen


# ============================================================
# FILTRAR ZONAS PRIORITARIAS
# ============================================================

def filtrar_zonas_prioritarias(resumen):

    condiciones = []

    for anio, departamento in ZONAS_PRIORITARIAS:

        condiciones.append(
            (resumen["ano"] == anio)
            & (resumen["departamento"] == departamento)
        )

    mascara = condiciones[0]

    for condicion in condiciones[1:]:
        mascara = mascara | condicion

    prioritarios = resumen.loc[mascara].copy()

    prioritarios = prioritarios.sort_values(
        ["ano", "copias_adicionales"],
        ascending=[True, False]
    )

    return prioritarios


# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

def mostrar_resultados(prioritarios):

    print("\nDUPLICADOS POR PROVINCIA Y DISTRITO")
    print("=" * 110)

    for anio, departamento in ZONAS_PRIORITARIAS:

        datos = prioritarios[
            (prioritarios["ano"] == anio)
            & (prioritarios["departamento"] == departamento)
        ]

        print(
            f"\nAÑO {anio} | DEPARTAMENTO: {departamento}"
        )

        print("-" * 110)

        if datos.empty:
            print("No se encontraron registros.")
            continue

        print(
            datos.to_string(index=False)
        )

        print(
            "\nCopias adicionales:",
            f"{datos['copias_adicionales'].sum():,}"
        )


# ============================================================
# VALIDAR RESULTADOS
# ============================================================

def validar_resultados(resumen):

    print("\nVALIDACIÓN GENERAL")
    print("=" * 75)

    total_grupos = int(
        resumen["grupos_duplicados"].sum()
    )

    total_copias = int(
        resumen["copias_adicionales"].sum()
    )

    print(f"Grupos duplicados: {total_grupos:,}")
    print(f"Copias adicionales: {total_copias:,}")

    if total_grupos != 95078:
        raise ValueError(
            "La cantidad de grupos no coincide con la auditoría general."
        )

    if total_copias != 149433:
        raise ValueError(
            "Las copias adicionales no coinciden con la auditoría general."
        )

    print("Los totales coinciden con la auditoría general.")


# ============================================================
# GUARDAR INFORMES
# ============================================================

def guardar_informes(resumen, prioritarios):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    resumen.to_csv(
        ARCHIVO_COMPLETO,
        index=False,
        encoding="utf-8-sig"
    )

    prioritarios.to_csv(
        ARCHIVO_PRIORITARIO,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nINFORMES GENERADOS")
    print("=" * 75)

    print(ARCHIVO_COMPLETO)
    print(ARCHIVO_PRIORITARIO)


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 75)
    print("AUDITORÍA DE DUPLICADOS POR PROVINCIA Y DISTRITO")
    print("=" * 75)

    df = cargar_dataset()

    resumen = analizar_duplicados(df)

    prioritarios = filtrar_zonas_prioritarias(
        resumen
    )

    mostrar_resultados(prioritarios)

    validar_resultados(resumen)

    guardar_informes(
        resumen,
        prioritarios
    )

    print("\nPROCESO FINALIZADO")
    print("=" * 75)

    print("Dataset original sin modificaciones.")
    print("No se eliminaron registros.")


if __name__ == "__main__":
    main()

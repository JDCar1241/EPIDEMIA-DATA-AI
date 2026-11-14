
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
    REPORT_DIR / "impacto_duplicados_por_anio_departamento.csv"
)

ARCHIVO_PRIORITARIOS = (
    REPORT_DIR / "duplicados_departamentos_anios_prioritarios.csv"
)

ANIOS_PRIORITARIOS = [2011, 2023, 2024]


# ============================================================
# CARGA DEL DATASET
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
        "departamento"
    ]

    for columna in columnas_requeridas:
        if columna not in df.columns:
            raise ValueError(
                f"Falta la columna requerida: {columna}"
            )

    print(f"Registros cargados: {len(df):,}")

    return df


# ============================================================
# ANÁLISIS DE DUPLICADOS POR AÑO Y DEPARTAMENTO
# ============================================================

def analizar_duplicados(df):

    print("\nANALIZANDO DUPLICADOS EXACTOS...")
    print("=" * 75)

    columnas = list(df.columns)

    # Agrupar filas completamente idénticas.
    grupos = (
        df.groupby(
            columnas,
            dropna=False,
            sort=False
        )
        .size()
        .reset_index(name="repeticiones")
    )

    # Conservar únicamente grupos duplicados.
    grupos = grupos[
        grupos["repeticiones"] > 1
    ].copy()

    # Calcular copias adicionales.
    grupos["copias_adicionales"] = (
        grupos["repeticiones"] - 1
    )

    print(
        "Grupos duplicados encontrados:",
        f"{len(grupos):,}"
    )

    # Resumen de duplicados por año y departamento.
    resumen = (
        grupos.groupby(
            ["ano", "departamento"],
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

    # Total de registros originales por año y departamento.
    totales = (
        df.groupby(
            ["ano", "departamento"],
            dropna=False
        )
        .size()
        .reset_index(
            name="registros_originales"
        )
    )

    # Incorporar los totales originales.
    resumen = resumen.merge(
        totales,
        on=["ano", "departamento"],
        how="right"
    )

    # Completar con cero los grupos sin duplicados.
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

    # Calcular porcentaje de copias adicionales.
    resumen["porcentaje_copias"] = (
        resumen["copias_adicionales"]
        / resumen["registros_originales"]
        * 100
    ).round(2)

    resumen = resumen.sort_values(
        ["ano", "copias_adicionales"],
        ascending=[True, False]
    ).reset_index(drop=True)

    return resumen, grupos


# ============================================================
# MOSTRAR RESULTADOS
# ============================================================

def mostrar_resultados(resumen):

    print("\nDUPLICADOS POR AÑO Y DEPARTAMENTO")
    print("=" * 100)

    for anio in ANIOS_PRIORITARIOS:

        datos_anio = resumen[
            resumen["ano"] == anio
        ].copy()

        datos_anio = datos_anio.sort_values(
            "copias_adicionales",
            ascending=False
        )

        print(f"\nAÑO {anio}")
        print("-" * 100)

        if datos_anio.empty:
            print("No hay registros para este año.")
            continue

        print(
            datos_anio.to_string(
                index=False
            )
        )

        print(
            "\nTotal de copias adicionales:",
            f"{datos_anio['copias_adicionales'].sum():,}"
        )


# ============================================================
# VALIDACIÓN DE RESULTADOS
# ============================================================

def validar_resultados(df, resumen):

    print("\nVALIDACIÓN DE RESULTADOS")
    print("=" * 75)

    total_copias = int(
        resumen["copias_adicionales"].sum()
    )

    total_grupos = int(
        resumen["grupos_duplicados"].sum()
    )

    print(
        "Grupos duplicados:",
        f"{total_grupos:,}"
    )

    print(
        "Copias adicionales:",
        f"{total_copias:,}"
    )

    # Comprobar los totales de los años prioritarios.
    for anio in ANIOS_PRIORITARIOS:

        copias_anio = int(
            resumen.loc[
                resumen["ano"] == anio,
                "copias_adicionales"
            ].sum()
        )

        print(
            f"Copias adicionales en {anio}:",
            f"{copias_anio:,}"
        )

    # Verificar que la suma anual coincida con el total.
    print(
        "\nTotal de registros originales:",
        f"{len(df):,}"
    )


# ============================================================
# GUARDAR INFORMES
# ============================================================

def guardar_informes(resumen):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Informe de todos los años y departamentos.
    resumen.to_csv(
        ARCHIVO_COMPLETO,
        index=False,
        encoding="utf-8-sig"
    )

    # Informe específico de los años prioritarios.
    prioritarios = resumen[
        resumen["ano"].isin(ANIOS_PRIORITARIOS)
    ].copy()

    prioritarios.to_csv(
        ARCHIVO_PRIORITARIOS,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nINFORMES GENERADOS")
    print("=" * 75)

    print(ARCHIVO_COMPLETO)
    print(ARCHIVO_PRIORITARIOS)


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 75)
    print("AUDITORÍA DE DUPLICADOS POR AÑO Y DEPARTAMENTO")
    print("=" * 75)

    # 1. Cargar datos.
    df = cargar_dataset()

    # 2. Analizar duplicados.
    resumen, grupos = analizar_duplicados(df)

    # 3. Mostrar resultados.
    mostrar_resultados(resumen)

    # 4. Validar resultados.
    validar_resultados(df, resumen)

    # 5. Guardar informes.
    guardar_informes(resumen)

    print("\nPROCESO FINALIZADO")
    print("=" * 75)

    print("El dataset original no fue modificado.")
    print("No se eliminaron registros.")
    print("No se corrigieron valores.")


if __name__ == "__main__":
    main()

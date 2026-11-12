
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    print("Cargando dataset original...")

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        low_memory=False
    )

    columnas = list(df.columns)

    print("Analizando grupos de duplicados exactos...")

    # Agrupar utilizando todas las columnas originales.
    grupos = (
        df.groupby(columnas, dropna=False)
        .size()
        .reset_index(name="repeticiones")
    )

    # Conservar únicamente los grupos repetidos.
    grupos = grupos[grupos["repeticiones"] > 1].copy()

    # Copias adicionales por combinación exacta.
    grupos["copias_adicionales"] = grupos["repeticiones"] - 1

    # Resumen anual.
    resumen = (
        grupos.groupby("ano")
        .agg(
            grupos_duplicados=("repeticiones", "size"),
            filas_en_grupos=("repeticiones", "sum"),
            copias_adicionales=("copias_adicionales", "sum")
        )
        .reset_index()
    )

    # Total original por año.
    totales = (
        df.groupby("ano")
        .size()
        .reset_index(name="registros_originales")
    )

    resumen = resumen.merge(totales, on="ano", how="right")

    resumen = resumen.fillna(0)

    resumen["porcentaje_copias"] = (
        resumen["copias_adicionales"]
        / resumen["registros_originales"]
        * 100
    ).round(2)

    resumen = resumen.sort_values("ano")

    print("\nDUPLICADOS POR AÑO")
    print("=" * 75)

    print(resumen.to_string(index=False))

    # Guardar informe.
    salida = REPORT_DIR / "impacto_duplicados_por_anio.csv"

    resumen.to_csv(
        salida,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nInforme generado:")
    print(salida)

    print("\nNo se modificó el dataset original.")


if __name__ == "__main__":
    main()

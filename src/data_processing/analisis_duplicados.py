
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

    print("\nANÁLISIS DE DUPLICADOS EXACTOS")
    print("=" * 55)

    columnas = list(df.columns)

    # Identificar todas las filas que pertenecen
    # a grupos de duplicados exactos.
    filas_duplicadas = df[
        df.duplicated(subset=columnas, keep=False)
    ]

    # Agrupar filas idénticas y contar sus repeticiones.
    grupos = (
        filas_duplicadas
        .groupby(columnas, dropna=False)
        .size()
        .reset_index(name="repeticiones")
        .sort_values("repeticiones", ascending=False)
    )

    total_filas = len(df)
    total_filas_en_grupos = len(filas_duplicadas)
    total_grupos = len(grupos)
    copias_adicionales = int((grupos["repeticiones"] - 1).sum())

    print(f"Total de registros: {total_filas:,}")
    print(f"Filas pertenecientes a grupos duplicados: {total_filas_en_grupos:,}")
    print(f"Cantidad de grupos duplicados: {total_grupos:,}")
    print(f"Copias adicionales: {copias_adicionales:,}")

    print(
        "\nMayor número de repeticiones de una misma fila:",
        grupos["repeticiones"].max()
    )

    print("\nDistribución del tamaño de los grupos:")

    distribucion = (
        grupos["repeticiones"]
        .value_counts()
        .sort_index()
        .rename_axis("cantidad_repeticiones")
        .reset_index(name="cantidad_grupos")
    )

    print(distribucion.to_string(index=False))

    print("\n20 registros más repetidos:")

    print(
        grupos.head(20)[
            ["ano", "semana", "departamento", "provincia",
             "distrito", "enfermedad", "diagnostic",
             "tipo_dx", "repeticiones"]
        ].to_string(index=False)
    )

    # Guardar informes
    grupos.head(100).to_csv(
        REPORT_DIR / "grupos_duplicados_frecuentes.csv",
        index=False,
        encoding="utf-8-sig"
    )

    distribucion.to_csv(
        REPORT_DIR / "distribucion_duplicados.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nInformes generados:")
    print("- data/reports/grupos_duplicados_frecuentes.csv")
    print("- data/reports/distribucion_duplicados.csv")

    print("\nNo se eliminó ningún registro.")


if __name__ == "__main__":
    main()

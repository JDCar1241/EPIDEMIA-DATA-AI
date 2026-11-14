
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO = (
    BASE_DIR / "data" / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

SALIDA = BASE_DIR / "data" / "reports"


def main():

    print("=" * 70)
    print("AUDITORÍA DE LA VARIABLE DIRESA")
    print("=" * 70)

    columnas = [
        "departamento",
        "provincia",
        "distrito",
        "ano",
        "ubigeo",
        "diresa"
    ]

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        sep=",",
        usecols=columnas,
        dtype="string",
        low_memory=False
    )

    print("\n1. RESUMEN")

    print(f"Total de registros: {len(df):,}")
    print(f"Valores nulos: {df['diresa'].isna().sum():,}")
    print(f"Códigos diferentes: {df['diresa'].nunique()}")

    print("\n2. FRECUENCIA DE DIRESA")

    print(
        df["diresa"]
        .value_counts(dropna=False)
        .head(40)
        .to_string()
    )

    print("\n3. REGISTROS CON DIRESA NULA")

    nulos = df[df["diresa"].isna()].copy()

    print(f"Cantidad: {len(nulos)}")

    if not nulos.empty:
        print(nulos.to_string(index=False))

    print("\n4. DISTRIBUCIÓN GEOGRÁFICA DE LOS NULOS")

    if not nulos.empty:
        print(
            nulos.groupby(
                ["departamento", "provincia", "distrito"],
                dropna=False
            ).size().to_string()
        )

    print("\n5. LONGITUD DE LOS CÓDIGOS")

    longitudes = df["diresa"].dropna().str.len()

    print(longitudes.value_counts().sort_index().to_string())

    SALIDA.mkdir(parents=True, exist_ok=True)

    archivo_salida = SALIDA / "auditoria_diresa.csv"

    nulos.to_csv(
        archivo_salida,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte guardado: {archivo_salida}")
    print("\nDataset original sin modificaciones.")


if __name__ == "__main__":
    main()

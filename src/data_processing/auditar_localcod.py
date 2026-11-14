
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO = (
    BASE_DIR / "data" / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

SALIDA = BASE_DIR / "data" / "reports"


def main():

    print("=" * 75)
    print("DISTRIBUCIÓN GEOGRÁFICA DE LOCALCOD NO NUMÉRICOS")
    print("=" * 75)

    columnas = [
        "departamento",
        "provincia",
        "distrito",
        "ubigeo",
        "localcod"
    ]

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        sep=",",
        usecols=columnas,
        dtype="string",
        low_memory=False
    )

    codigos = df["localcod"].str.strip()

    mascara = (
        codigos.notna()
        & ~codigos.str.fullmatch(r"\d+", na=False)
        & codigos.ne("0")
    )

    resultado = df.loc[mascara].copy()

    print("\n1. REGISTROS NO NUMÉRICOS")
    print(f"Total: {len(resultado):,}")

    print("\n2. DISTRIBUCIÓN POR DEPARTAMENTO")

    print(
        resultado.groupby("departamento")
        .size()
        .sort_values(ascending=False)
        .to_string()
    )

    print("\n3. DISTRIBUCIÓN POR PROVINCIA")

    print(
        resultado.groupby(
            ["departamento", "provincia"]
        )
        .size()
        .sort_values(ascending=False)
        .head(30)
        .to_string()
    )

    print("\n4. TIPOS DE VALORES ENCONTRADOS")

    resultado["tipo_localcod"] = resultado["localcod"].str.contains(
        r"[A-Za-z]",
        regex=True,
        na=False
    ).map({
        True: "Contiene letras",
        False: "Otro valor no numérico"
    })

    print(resultado["tipo_localcod"].value_counts().to_string())

    print("\n5. CANTIDAD DE CÓDIGOS DIFERENTES")

    print(resultado["localcod"].nunique())

    SALIDA.mkdir(parents=True, exist_ok=True)

    archivo = SALIDA / "distribucion_localcod_no_numericos.csv"

    resultado.to_csv(
        archivo,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte guardado: {archivo}")
    print("\nDataset original sin modificaciones.")


if __name__ == "__main__":
    main()

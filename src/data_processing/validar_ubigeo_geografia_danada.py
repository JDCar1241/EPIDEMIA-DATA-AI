
from pathlib import Path
import pandas as pd

ARCHIVO = Path(
    "data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

COLUMNAS = [
    "departamento",
    "provincia",
    "distrito",
    "ubigeo"
]


def main():
    print("=" * 75)
    print("VALIDACION DE UBIGEO EN GEOGRAFIA DANADA")
    print("=" * 75)

    print("\n1. Cargando datos originales...")

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        dtype={
            "departamento": "string",
            "provincia": "string",
            "distrito": "string",
            "ubigeo": "string"
        },
        usecols=COLUMNAS
    )

    print(f"Registros cargados: {len(df):,}")

    print("\n2. Identificando distritos con caracteres dañados...")

    afectados = df[
        df["distrito"].str.contains("�", na=False)
    ].copy()

    print(f"Registros afectados: {len(afectados):,}")

    print("\n3. Comprobando códigos UBIGEO...")

    resumen = (
        afectados
        .groupby("ubigeo", dropna=False)
        .agg(
            registros=("distrito", "size"),
            departamentos=("departamento", "nunique"),
            provincias=("provincia", "nunique"),
            distritos=("distrito", "nunique"),
            departamento=("departamento", "first"),
            provincia=("provincia", "first"),
            distrito=("distrito", "first")
        )
        .reset_index()
    )

    resumen["longitud_ubigeo"] = (
        resumen["ubigeo"].str.len()
    )

    print("\n4. Resultado por UBIGEO:")
    print(resumen.to_string(index=False))

    print("\n5. Códigos con posibles inconsistencias:")

    inconsistentes = resumen[
        (resumen["departamentos"] > 1) |
        (resumen["provincias"] > 1) |
        (resumen["distritos"] > 1) |
        (resumen["longitud_ubigeo"] != 6)
    ]

    if inconsistentes.empty:
        print("No se encontraron inconsistencias internas.")
    else:
        print(inconsistentes.to_string(index=False))

    salida = Path(
        "data/reports/validacion_ubigeo_geografia_danada.csv"
    )

    resumen.to_csv(
        salida,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte generado: {salida}")
    print("\nNo se modificaron los datos originales.")


if __name__ == "__main__":
    main()

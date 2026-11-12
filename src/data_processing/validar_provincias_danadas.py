
from pathlib import Path
import pandas as pd

ARCHIVO = Path(
    "data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

SALIDA = Path(
    "data/reports/validacion_provincias_danadas.csv"
)


def main():
    print("=" * 75)
    print("VALIDACION DE PROVINCIAS CON CARACTERES DANADOS")
    print("=" * 75)

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        dtype={
            "departamento": "string",
            "provincia": "string",
            "distrito": "string",
            "ubigeo": "string"
        },
        usecols=[
            "departamento",
            "provincia",
            "distrito",
            "ubigeo"
        ]
    )

    afectados = df[
        df["provincia"].str.contains("�", na=False)
    ].copy()

    # El código provincial corresponde a los primeros cuatro
    # caracteres del UBIGEO distrital.
    afectados["ubigeo_provincial"] = (
        afectados["ubigeo"].str[:4]
    )

    resumen = (
        afectados
        .groupby(
            [
                "departamento",
                "provincia",
                "ubigeo_provincial"
            ],
            dropna=False
        )
        .agg(
            registros=("provincia", "size"),
            distritos=("distrito", "nunique"),
            ubigeos_distritales=("ubigeo", "nunique")
        )
        .reset_index()
        .sort_values("registros", ascending=False)
    )

    print("\n1. PROVINCIAS AFECTADAS Y SUS CODIGOS")
    print(resumen.to_string(index=False))

    print("\n2. DISTRITOS ASOCIADOS")

    distritos = (
        afectados[
            [
                "departamento",
                "provincia",
                "distrito",
                "ubigeo"
            ]
        ]
        .drop_duplicates()
        .sort_values(
            ["departamento", "provincia", "ubigeo"]
        )
    )

    print(distritos.to_string(index=False))

    resumen.to_csv(
        SALIDA,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte generado: {SALIDA}")
    print("\nNo se modificaron los datos originales.")


if __name__ == "__main__":
    main()

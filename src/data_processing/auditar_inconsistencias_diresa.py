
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
    print("AUDITORÍA DE COMBINACIONES DIRESA - DEPARTAMENTO")
    print("=" * 75)

    columnas = [
        "departamento",
        "provincia",
        "distrito",
        "localidad",
        "ano",
        "semana",
        "diresa",
        "ubigeo"
    ]

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        sep=",",
        usecols=columnas,
        dtype="string",
        low_memory=False
    )

    # Excluir temporalmente los registros sin DIRESA
    validos = df.dropna(
        subset=["departamento", "diresa"]
    ).copy()

    # Contar cada combinación
    frecuencias = (
        validos.groupby(
            ["diresa", "departamento"]
        )
        .size()
        .reset_index(name="registros")
    )

    # Identificar códigos DIRESA asociados a más
    # de un departamento
    codigos_multiples = (
        frecuencias.groupby("diresa")["departamento"]
        .nunique()
    )

    codigos_multiples = codigos_multiples[
        codigos_multiples > 1
    ].index

    # Identificar combinaciones minoritarias:
    # menos de 100 registros
    sospechosas = frecuencias[
        (frecuencias["diresa"].isin(codigos_multiples))
        & (frecuencias["registros"] < 100)
    ]

    print("\n1. COMBINACIONES MINORITARIAS")

    if sospechosas.empty:
        print("No se encontraron combinaciones.")
        return

    print(
        sospechosas.sort_values(
            "registros"
        ).to_string(index=False)
    )

    # Extraer los registros originales completos
    seleccion = sospechosas[
        ["diresa", "departamento"]
    ]

    detalle = validos.merge(
        seleccion,
        on=["diresa", "departamento"],
        how="inner"
    )

    print("\n2. DETALLE DE LOS REGISTROS")

    print("Total de registros extraídos:", len(detalle))

    print(
        detalle.groupby(
            ["diresa", "departamento", "ano"]
        )
        .size()
        .reset_index(name="registros")
        .to_string(index=False)
    )

    print("\n3. UBIGEO Y DISTRIBUCIÓN GEOGRÁFICA")

    print(
        detalle.groupby(
            ["diresa", "departamento", "provincia",
             "distrito", "ubigeo"]
        )
        .size()
        .reset_index(name="registros")
        .to_string(index=False)
    )

    # Guardar auditoría
    SALIDA.mkdir(parents=True, exist_ok=True)

    archivo = (
        SALIDA / "inconsistencias_diresa_detalle.csv"
    )

    detalle.to_csv(
        archivo,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte guardado: {archivo}")
    print("Dataset original sin modificaciones.")


if __name__ == "__main__":
    main()

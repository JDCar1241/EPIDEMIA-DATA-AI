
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
    print("REVISIÓN DE CORRESPONDENCIA DIRESA - DEPARTAMENTO")
    print("=" * 75)

    columnas = ["departamento", "diresa", "ano"]

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        sep=",",
        usecols=columnas,
        dtype="string",
        low_memory=False
    )

    # 1. Relación entre DIRESA y departamento

    datos_validos = df.dropna(
        subset=["departamento", "diresa"]
    )

    relacion = (
        datos_validos.groupby(
            ["diresa", "departamento"]
        )
        .size()
        .reset_index(name="registros")
        .sort_values(
            ["diresa", "registros"],
            ascending=[True, False]
        )
    )

    print("\n1. CORRESPONDENCIA DIRESA - DEPARTAMENTO")
    print(relacion.to_string(index=False))

    # 2. Códigos DIRESA asociados a varios departamentos

    departamentos_por_diresa = (
        relacion.groupby("diresa")["departamento"]
        .nunique()
    )

    multiples_departamentos = departamentos_por_diresa[
        departamentos_por_diresa > 1
    ]

    print("\n2. DIRESA ASOCIADAS A VARIOS DEPARTAMENTOS")

    if multiples_departamentos.empty:
        print("No se encontraron casos.")
    else:
        print(multiples_departamentos.to_string())

    # 3. Departamentos asociados a varios códigos DIRESA

    diresas_por_departamento = (
        relacion.groupby("departamento")["diresa"]
        .nunique()
    )

    multiples_diresas = diresas_por_departamento[
        diresas_por_departamento > 1
    ]

    print("\n3. DEPARTAMENTOS CON VARIOS CÓDIGOS DIRESA")

    if multiples_diresas.empty:
        print("No se encontraron casos.")
    else:
        print(multiples_diresas.to_string())

    # 4. Revisión de códigos poco frecuentes

    print("\n4. REVISIÓN DE LOS CÓDIGOS 18 Y 33")

    casos_especiales = datos_validos[
        datos_validos["diresa"].isin(["18", "33"])
    ]

    print(
        casos_especiales.groupby(
            ["diresa", "departamento", "ano"]
        )
        .size()
        .reset_index(name="registros")
        .to_string(index=False)
    )

    # 5. Guardar resultados

    SALIDA.mkdir(parents=True, exist_ok=True)

    archivo_salida = (
        SALIDA / "mapeo_diresa_departamento.csv"
    )

    relacion.to_csv(
        archivo_salida,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nReporte guardado: {archivo_salida}")
    print("\nDataset original sin modificaciones.")


if __name__ == "__main__":
    main()

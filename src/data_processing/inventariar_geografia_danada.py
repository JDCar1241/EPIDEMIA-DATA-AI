
from pathlib import Path
import pandas as pd

ARCHIVO = Path(
    "data/reports/nombres_geograficos_con_caracter_danado.csv"
)

REPORTES = Path("data/reports")
REPORTES.mkdir(parents=True, exist_ok=True)


def main():
    print("=" * 75)
    print("INVENTARIO DE NOMBRES GEOGRAFICOS CON CARACTERES DANADOS")
    print("=" * 75)

    if not ARCHIVO.exists():
        raise FileNotFoundError(f"No existe el archivo: {ARCHIVO}")

    df = pd.read_csv(
        ARCHIVO,
        encoding="utf-8-sig",
        dtype="string"
    )

    print(f"\nRegistros afectados: {len(df):,}")

    # Provincias afectadas.
    provincias = (
        df[df["provincia"].str.contains("�", na=False)]
        .groupby(
            ["departamento", "provincia"],
            dropna=False
        )
        .size()
        .reset_index(name="registros_afectados")
        .sort_values("registros_afectados", ascending=False)
    )

    # Distritos afectados.
    distritos = (
        df[df["distrito"].str.contains("�", na=False)]
        .groupby(
            ["departamento", "provincia", "distrito"],
            dropna=False
        )
        .size()
        .reset_index(name="registros_afectados")
        .sort_values("registros_afectados", ascending=False)
    )

    # Incorporar UBIGEO desde el reporte original.
    if "ubigeo" in df.columns:
        distritos = (
            df[df["distrito"].str.contains("�", na=False)]
            .groupby(
                ["departamento", "provincia", "distrito", "ubigeo"],
                dropna=False
            )
            .size()
            .reset_index(name="registros_afectados")
            .sort_values("registros_afectados", ascending=False)
        )

    # Localidades afectadas.
    localidades = (
        df[df["localidad"].str.contains("�", na=False)]
        .groupby(
            ["departamento", "provincia", "distrito", "localidad"],
            dropna=False
        )
        .size()
        .reset_index(name="registros_afectados")
        .sort_values("registros_afectados", ascending=False)
    )

    print("\n1. PROVINCIAS AFECTADAS")
    print(provincias.to_string(index=False))

    print("\n2. DISTRITOS AFECTADOS")
    print(distritos.to_string(index=False))

    print("\n3. LOCALIDADES AFECTADAS")
    print(localidades.to_string(index=False))

    provincias.to_csv(
        REPORTES / "inventario_provincias_danadas.csv",
        index=False,
        encoding="utf-8-sig"
    )

    distritos.to_csv(
        REPORTES / "inventario_distritos_danados.csv",
        index=False,
        encoding="utf-8-sig"
    )

    localidades.to_csv(
        REPORTES / "inventario_localidades_danadas.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\n4. ARCHIVOS GENERADOS")
    print("data/reports/inventario_provincias_danadas.csv")
    print("data/reports/inventario_distritos_danados.csv")
    print("data/reports/inventario_localidades_danadas.csv")

    print("\nNo se modifico el dataset original.")


if __name__ == "__main__":
    main()

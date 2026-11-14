
from pathlib import Path
import csv
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"

COLUMNAS_TEXTO = [
    "departamento",
    "provincia",
    "distrito",
    "localidad",
    "enfermedad",
    "diagnostic",
    "tipo_dx",
    "diresa",
    "ubigeo",
    "localcod",
    "tipo_edad",
    "sexo",
]

COLUMNAS_NUMERICAS = [
    "ano",
    "semana",
    "edad",
]

TIPOS_LECTURA = {
    **{columna: "string" for columna in COLUMNAS_TEXTO},
    **{columna: "int64" for columna in COLUMNAS_NUMERICAS},
}


def detectar_separador(ruta):
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        muestra = archivo.read(50000)

    try:
        return csv.Sniffer().sniff(
            muestra,
            delimiters=",;\t|",
        ).delimiter
    except csv.Error:
        return ","


def cargar_dataset():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo original: {CSV_PATH}"
        )

    separador = detectar_separador(CSV_PATH)

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        sep=separador,
        dtype=TIPOS_LECTURA,
        low_memory=False,
    )

    if "ubigeo" not in df.columns:
        raise ValueError("No existe la columna UBIGEO.")

    return df


def revisar_ubigeo(df):
    print("\n1. REVISION DE UBIGEO")
    print("-" * 65)

    ubigeo = df["ubigeo"]

    if not isinstance(ubigeo.dtype, pd.StringDtype):
        raise TypeError(
            "UBIGEO no fue cargado como texto."
        )

    longitudes = (
        ubigeo.str.len()
        .value_counts(dropna=False)
        .sort_index()
    )

    print("Distribucion de longitudes:")
    print(longitudes.to_string())

    cantidad_cinco = int(
        (ubigeo.str.len() == 5).sum()
    )

    cantidad_seis = int(
        (ubigeo.str.len() == 6).sum()
    )

    cantidad_nulos = int(ubigeo.isna().sum())

    print(f"\nUBIGEO de cinco caracteres: {cantidad_cinco:,}")
    print(f"UBIGEO de seis caracteres: {cantidad_seis:,}")
    print(f"UBIGEO nulos: {cantidad_nulos:,}")

    resumen = (
        df.assign(longitud_ubigeo=ubigeo.str.len())
        .groupby(
            "longitud_ubigeo",
            dropna=False,
        )
        .agg(
            registros=("ubigeo", "size"),
            codigos_diferentes=("ubigeo", "nunique"),
        )
        .reset_index()
    )

    resumen.to_csv(
        REPORT_DIR / "revision_longitudes_ubigeo.csv",
        index=False,
        encoding="utf-8-sig",
    )

    # Revisar consistencia de los códigos originales.
    consistencia = (
        df.groupby("ubigeo", dropna=False)
        .agg(
            departamentos=("departamento", "nunique"),
            provincias=("provincia", "nunique"),
            distritos=("distrito", "nunique"),
            registros=("ubigeo", "size"),
        )
        .reset_index()
    )

    inconsistentes = consistencia[
        (consistencia["departamentos"] > 1)
        | (consistencia["provincias"] > 1)
        | (consistencia["distritos"] > 1)
    ]

    print(
        "\nUBIGEO asociados a mas de un nombre geografico:",
        f"{len(inconsistentes):,}",
    )

    inconsistentes.to_csv(
        REPORT_DIR / "ubigeo_inconsistentes.csv",
        index=False,
        encoding="utf-8-sig",
    )


def revisar_nombres_danados(df):
    print("\n2. VALORES GEOGRAFICOS CON CARACTERES DANADOS")
    print("-" * 65)

    for columna in [
        "provincia",
        "distrito",
        "localidad",
    ]:
        afectados = df[
            df[columna].str.contains(
                "\uFFFD",
                regex=False,
                na=False,
            )
        ]

        frecuencias = (
            afectados[columna]
            .value_counts(dropna=False)
            .head(30)
            .reset_index()
        )

        frecuencias.columns = [
            "valor_afectado",
            "frecuencia",
        ]

        print(f"\nColumna: {columna}")
        print(f"Registros afectados: {len(afectados):,}")
        print(frecuencias.to_string(index=False))

        frecuencias.to_csv(
            REPORT_DIR / f"valores_danados_{columna}.csv",
            index=False,
            encoding="utf-8-sig",
        )


def main():
    print("=" * 75)
    print("REVISION GEOGRAFICA DEL DATASET ORIGINAL")
    print("=" * 75)

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nCargando dataset...")

    df = cargar_dataset()

    print(f"Registros: {len(df):,}")
    print(f"Columnas: {len(df.columns)}")

    revisar_ubigeo(df)
    revisar_nombres_danados(df)

    print("\n" + "=" * 75)
    print("REVISION FINALIZADA")
    print("=" * 75)
    print("UBIGEO fue tratado como texto desde la lectura.")
    print("No se aplico zfill ni se modificaron codigos.")
    print("No se modifico el dataset original.")


if __name__ == "__main__":
    main()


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


def detectar_formato(ruta):
    for encoding in ["utf-8-sig", "cp1252", "latin1"]:
        try:
            with open(
                ruta,
                "r",
                encoding=encoding,
                newline="",
            ) as archivo:
                muestra = archivo.read(50000)

            try:
                dialecto = csv.Sniffer().sniff(
                    muestra,
                    delimiters=",;\t|",
                )
                separador = dialecto.delimiter
            except csv.Error:
                separador = ","

            return encoding, separador

        except UnicodeDecodeError:
            continue

    raise ValueError(
        "No se pudo detectar la codificacion del archivo."
    )


def cargar_dataset():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"No se encontro el dataset: {CSV_PATH}"
        )

    encoding, separador = detectar_formato(CSV_PATH)

    df = pd.read_csv(
        CSV_PATH,
        encoding=encoding,
        sep=separador,
        dtype=TIPOS_LECTURA,
        low_memory=False,
    )

    if "ubigeo" not in df.columns:
        raise ValueError("No existe la columna UBIGEO.")

    return df


def revisar_ubigeo(df):
    print("\n" + "=" * 65)
    print("1. REVISION DE LONGITUDES UBIGEO")
    print("=" * 65)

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

    print("\nDistribucion de longitudes:")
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
        ubigeo.str.len()
        .value_counts(dropna=False)
        .rename_axis("longitud")
        .reset_index(name="registros")
        .sort_values("longitud", na_position="last")
    )

    resumen.to_csv(
        REPORT_DIR / "diagnostico_longitudes_ubigeo.csv",
        index=False,
        encoding="utf-8-sig",
    )

    registros_cinco = df[
        ubigeo.str.len() == 5
    ].copy()

    if not registros_cinco.empty:
        registros_cinco.to_csv(
            REPORT_DIR / "revision_ubigeo_5_caracteres.csv",
            index=False,
            encoding="utf-8-sig",
        )
        print(
            "\nSe guardaron registros para revisar "
            "UBIGEO de cinco caracteres."
        )
    else:
        archivo_anterior = (
            REPORT_DIR / "revision_ubigeo_5_digitos.csv"
        )

        if archivo_anterior.exists():
            archivo_anterior.unlink()

        print(
            "\nNo existen UBIGEO de cinco caracteres. "
            "No se genero un archivo de registros inexistentes."
        )


def revisar_edades(df):
    print("\n" + "=" * 65)
    print("2. REGISTROS CON EDADES ANOMALAS")
    print("=" * 65)

    edades = df[
        (df["tipo_edad"] == "A")
        & (df["edad"] > 120)
    ].copy()

    print(f"Total: {len(edades):,}")

    columnas = [
        "departamento",
        "provincia",
        "distrito",
        "localidad",
        "enfermedad",
        "ano",
        "semana",
        "edad",
        "tipo_edad",
        "sexo",
        "ubigeo",
    ]

    print(
        edades[columnas].to_string(index=False)
    )

    edades.to_csv(
        REPORT_DIR / "revision_edades_anomalas.csv",
        index=False,
        encoding="utf-8-sig",
    )


def revisar_caracteres_reemplazo(df):
    print("\n" + "=" * 65)
    print("3. REGISTROS CON CARACTERES DE REEMPLAZO")
    print("=" * 65)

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

        print(f"\nColumna: {columna}")
        print(f"Cantidad: {len(afectados):,}")

        print(
            afectados[
                [
                    "departamento",
                    "provincia",
                    "distrito",
                    "localidad",
                ]
            ].head(10).to_string(index=False)
        )


def main():
    print("=" * 75)
    print("DIAGNOSTICO FINAL DEL DATASET ORIGINAL")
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
    revisar_edades(df)
    revisar_caracteres_reemplazo(df)

    print("\n" + "=" * 75)
    print("DIAGNOSTICO FINALIZADO")
    print("=" * 75)
    print("UBIGEO fue cargado como texto desde el origen.")
    print("No se aplicaron normalizaciones ni rellenos.")
    print("Dataset original sin modificaciones.")
    print("Informes guardados en:", REPORT_DIR)


if __name__ == "__main__":
    main()

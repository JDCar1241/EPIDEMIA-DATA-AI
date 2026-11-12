from pathlib import Path
import pandas as pd
import csv

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = ROOT_DIR / "data" / "raw" / (
    "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    print("Cargando dataset...")

    with open(CSV_PATH, "r", encoding="utf-8-sig") as archivo:
        muestra = archivo.read(50000)

    try:
        separador = csv.Sniffer().sniff(
            muestra, delimiters=",;\t|"
        ).delimiter
    except csv.Error:
        separador = ","

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        sep=separador,
        low_memory=False
    )

    # ==================================================
    # 1. REVISIÓN DE UBIGEO
    # ==================================================

    print("\n1. REVISIÓN DE UBIGEO")

    ubigeo_original = df["ubigeo"].astype("string")

    df["ubigeo_candidato"] = ubigeo_original.str.zfill(6)

    registros_cinco = df[
        ubigeo_original.str.len() == 5
    ].copy()

    print("Registros con cinco dígitos:", len(registros_cinco))

    print("\nCódigos originales y candidatos normalizados:")

    resumen_ubigeo = (
        registros_cinco
        .groupby(
            ["ubigeo", "departamento", "provincia", "distrito"],
            dropna=False
        )
        .size()
        .reset_index(name="registros")
    )

    resumen_ubigeo["ubigeo_candidato"] = (
        resumen_ubigeo["ubigeo"]
        .astype("string")
        .str.zfill(6)
    )

    print(
        resumen_ubigeo.head(30).to_string(index=False)
    )

    resumen_ubigeo.to_csv(
        REPORT_DIR / "revision_codigos_ubigeo.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Comprobar consistencia geográfica después del relleno.
    consistencia = (
        df.groupby("ubigeo_candidato")
        .agg(
            departamentos=("departamento", "nunique"),
            provincias=("provincia", "nunique"),
            distritos=("distrito", "nunique"),
            registros=("ubigeo_candidato", "size")
        )
        .reset_index()
    )

    inconsistentes = consistencia[
        (consistencia["departamentos"] > 1) |
        (consistencia["provincias"] > 1) |
        (consistencia["distritos"] > 1)
    ]

    print("\nInconsistencias después de normalizar:")
    print(len(inconsistentes))

    inconsistentes.to_csv(
        REPORT_DIR / "ubigeo_candidatos_inconsistentes.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # ==================================================
    # 2. VALORES GEOGRÁFICOS CON CARACTERES DAÑADOS
    # ==================================================

    print("\n2. VALORES GEOGRÁFICOS CON CARACTERES DAÑADOS")

    for columna in ["provincia", "distrito", "localidad"]:

        afectados = df[
            df[columna].astype("string").str.contains(
                "\ufffd",
                regex=False,
                na=False
            )
        ]

        frecuencias = (
            afectados[columna]
            .value_counts(dropna=False)
            .head(30)
            .reset_index()
        )

        frecuencias.columns = ["valor_afectado", "frecuencia"]

        print(f"\nColumna: {columna}")
        print("Registros afectados:", len(afectados))
        print(frecuencias.to_string(index=False))

        frecuencias.to_csv(
            REPORT_DIR / f"valores_danados_{columna}.csv",
            index=False,
            encoding="utf-8-sig"
        )

    print("\nRevisión finalizada.")
    print("No se modificó el dataset original.")


if __name__ == "__main__":
    main()
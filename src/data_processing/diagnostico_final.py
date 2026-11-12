from pathlib import Path
import pandas as pd
import csv

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"


def detectar_formato(ruta):

    for encoding in ["utf-8-sig", "cp1252", "latin1"]:

        try:
            with open(ruta, "r", encoding=encoding, newline="") as f:
                muestra = f.read(50000)

            try:
                dialecto = csv.Sniffer().sniff(
                    muestra,
                    delimiters=",;\t|"
                )
                separador = dialecto.delimiter

            except csv.Error:
                separador = ","

            return encoding, separador

        except UnicodeDecodeError:
            continue

    raise ValueError("No se pudo detectar la codificación.")


def main():

    print("Cargando dataset...")

    encoding, separador = detectar_formato(CSV_PATH)

    df = pd.read_csv(
        CSV_PATH,
        encoding=encoding,
        sep=separador,
        low_memory=False
    )

    # --------------------------------------------------
    # 1. UBIGEO DE CINCO DÍGITOS
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("1. UBIGEO DE CINCO DÍGITOS")
    print("=" * 65)

    ubigeo = df["ubigeo"].astype("string")

    longitud = ubigeo.str.len()

    ubigeo_cinco = df[longitud == 5].copy()

    print("Total de registros:", len(ubigeo_cinco))

    print("\nMuestra de 30 registros:")

    print(
        ubigeo_cinco[
            ["departamento", "provincia", "distrito", "ubigeo"]
        ].head(30).to_string(index=False)
    )

    # --------------------------------------------------
    # 2. EDADES ANÓMALAS
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("2. REGISTROS CON EDADES ANÓMALAS")
    print("=" * 65)

    edades = df[
        (df["tipo_edad"] == "A") &
        (df["edad"] > 120)
    ].copy()

    print("Total:", len(edades))

    print(
        edades[
            [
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
                "ubigeo"
            ]
        ].to_string(index=False)
    )

    # --------------------------------------------------
    # 3. CARACTERES DE REEMPLAZO
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("3. REGISTROS CON CARACTERES DE REEMPLAZO")
    print("=" * 65)

    for columna in ["provincia", "distrito", "localidad"]:

        afectados = df[
            df[columna].astype("string").str.contains(
                "\ufffd",
                regex=False,
                na=False
            )
        ]

        print(f"\nColumna: {columna}")
        print("Cantidad:", len(afectados))

        print(
            afectados[
                ["departamento", "provincia", "distrito", "localidad"]
            ].head(10).to_string(index=False)
        )

    # --------------------------------------------------
    # 4. GUARDAR RESULTADOS
    # --------------------------------------------------

    ubigeo_cinco.to_csv(
        REPORT_DIR / "revision_ubigeo_5_digitos.csv",
        index=False,
        encoding="utf-8-sig"
    )

    edades.to_csv(
        REPORT_DIR / "revision_edades_anomalas.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDiagnóstico finalizado.")
    print("Se guardaron dos archivos de revisión.")


if __name__ == "__main__":
    main()
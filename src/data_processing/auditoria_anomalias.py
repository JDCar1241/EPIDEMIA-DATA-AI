"""
EPIDEMIA DATA AI
Módulo: Auditoría de anomalías del dataset de dengue
Responsable: Integrante 2

Este programa analiza posibles anomalías sin modificar
ni eliminar registros del dataset original.

Los códigos geográficos y demás campos categóricos
se cargan como texto para preservar ceros iniciales,
valores alfanuméricos y formatos originales.
"""

from pathlib import Path
import csv
import pandas as pd


# ==========================================================
# 1. RUTAS Y CONFIGURACIÓN
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = ROOT_DIR / "data" / "raw" / (
    "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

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

TIPOS_COLUMNAS = {
    **{columna: "string" for columna in COLUMNAS_TEXTO},
    **{columna: "int64" for columna in COLUMNAS_NUMERICAS},
}


# ==========================================================
# 2. FUNCIONES
# ==========================================================

def detectar_formato(ruta):
    """
    Detecta la codificación y el separador del archivo CSV.
    """

    for encoding in ["utf-8-sig", "cp1252", "latin1"]:

        try:
            with open(
                ruta,
                "r",
                encoding=encoding,
                newline=""
            ) as archivo:

                muestra = archivo.read(50000)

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

    raise ValueError(
        "No se pudo detectar la codificación del archivo."
    )


def guardar_csv(df, nombre):
    """
    Guarda un informe CSV sin modificar el dataset original.
    """

    ruta = REPORT_DIR / nombre

    df.to_csv(
        ruta,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Archivo generado: {ruta}")


def cargar_dataset(encoding, separador):
    """
    Carga el dataset preservando los tipos de datos.

    Las columnas categóricas y los códigos se cargan
    como string. Las columnas ano, semana y edad
    se cargan como int64.
    """

    df = pd.read_csv(
        CSV_PATH,
        encoding=encoding,
        sep=separador,
        dtype=TIPOS_COLUMNAS,
        low_memory=False
    )

    columnas_esperadas = (
        COLUMNAS_TEXTO + COLUMNAS_NUMERICAS
    )

    faltantes = [
        columna
        for columna in columnas_esperadas
        if columna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Faltan columnas obligatorias: {faltantes}"
        )

    return df


# ==========================================================
# 3. AUDITORÍA PRINCIPAL
# ==========================================================

def auditar():

    print("=" * 70)
    print("EPIDEMIA DATA AI - AUDITORÍA DE ANOMALÍAS")
    print("=" * 70)

    if not CSV_PATH.exists():

        print(f"No se encontró el archivo: {CSV_PATH}")
        return

    encoding, separador = detectar_formato(CSV_PATH)

    print(f"\nCodificación: {encoding}")
    print(f"Separador: {repr(separador)}")

    print("\nCargando dataset con tipos de datos controlados...")

    df = cargar_dataset(encoding, separador)

    print(f"Registros cargados: {len(df):,}")
    print(f"Columnas cargadas: {len(df.columns)}")

    print("\nTipos de datos utilizados:")

    print(df.dtypes.to_string())

    secciones = []


    # ======================================================
    # 4. ANÁLISIS DE EDADES
    # ======================================================

    print("\n" + "=" * 70)
    print("1. AUDITORÍA DE EDADES")
    print("=" * 70)

    print("\nDistribución de tipo_edad:")

    print(
        df["tipo_edad"].value_counts(dropna=False)
    )

    print("\nEstadísticas de edad por tipo_edad:")

    estadisticas_edades = (
        df.groupby("tipo_edad", dropna=False)["edad"]
        .agg(["count", "min", "median", "max"])
    )

    print(estadisticas_edades.to_string())

    # Edades superiores a 120 únicamente cuando la unidad es A.

    edades_altas = df[
        (df["tipo_edad"] == "A") &
        (df["edad"] > 120)
    ].copy()

    edades_negativas = df[
        df["edad"] < 0
    ].copy()

    print(
        "\nRegistros con edad mayor a 120 y tipo A: "
        f"{len(edades_altas):,}"
    )

    print(
        "Registros con edad negativa: "
        f"{len(edades_negativas):,}"
    )

    print("\n30 edades más altas con tipo A:")

    print(
        edades_altas[
            [
                "edad",
                "tipo_edad",
                "sexo",
                "ano",
                "departamento"
            ]
        ]
        .sort_values("edad", ascending=False)
        .head(30)
        .to_string(index=False)
    )

    guardar_csv(
        edades_altas,
        "edades_mayores_120.csv"
    )

    guardar_csv(
        edades_negativas,
        "edades_negativas.csv"
    )

    secciones.append(
        "AUDITORÍA DE EDADES\n"
        f"Registros con edad > 120 y tipo A: {len(edades_altas)}\n"
        f"Registros con edad negativa: {len(edades_negativas)}\n\n"
        + estadisticas_edades.to_string()
    )


    # ======================================================
    # 5. AUDITORÍA DE SEMANAS EPIDEMIOLÓGICAS
    # ======================================================

    print("\n" + "=" * 70)
    print("2. AUDITORÍA DE SEMANAS")
    print("=" * 70)

    semanas_por_ano = (
        df.groupby("ano")["semana"]
        .agg(["min", "max", "nunique", "count"])
        .reset_index()
    )

    print(semanas_por_ano.to_string(index=False))

    semanas_invalidas = df[
        (df["semana"] < 1) |
        (df["semana"] > 53)
    ].copy()

    semana_53 = df[
        df["semana"] == 53
    ].copy()

    print(
        "\nRegistros con semana menor a 1 o mayor a 53: "
        f"{len(semanas_invalidas):,}"
    )

    print(
        "Registros correspondientes a semana 53: "
        f"{len(semana_53):,}"
    )

    guardar_csv(
        semanas_por_ano,
        "semanas_por_ano.csv"
    )

    guardar_csv(
        semanas_invalidas,
        "semanas_invalidas.csv"
    )

    secciones.append(
        "AUDITORÍA DE SEMANAS\n"
        f"Registros con semana inválida: {len(semanas_invalidas)}\n"
        f"Registros con semana 53: {len(semana_53)}\n\n"
        + semanas_por_ano.to_string(index=False)
    )


    # ======================================================
    # 6. AUDITORÍA DE DUPLICADOS
    # ======================================================

    print("\n" + "=" * 70)
    print("3. AUDITORÍA DE DUPLICADOS")
    print("=" * 70)

    duplicados = df[
        df.duplicated(keep=False)
    ].copy()

    print(
        "Filas que pertenecen a grupos duplicados: "
        f"{len(duplicados):,}"
    )

    print("\nMuestra de hasta 20 filas duplicadas:")

    print(
        duplicados.head(20).to_string(index=False)
    )

    guardar_csv(
        duplicados.head(1000),
        "muestra_registros_duplicados.csv"
    )

    secciones.append(
        "AUDITORÍA DE DUPLICADOS\n"
        f"Filas que pertenecen a grupos duplicados: {len(duplicados)}\n"
        "Se guardó una muestra de hasta 1000 filas."
    )


    # ======================================================
    # 7. AUDITORÍA DE CÓDIGOS GEOGRÁFICOS
    # ======================================================

    print("\n" + "=" * 70)
    print("4. AUDITORÍA DE CÓDIGOS GEOGRÁFICOS")
    print("=" * 70)

    # UBIGEO ya está cargado como texto.
    # No se convierte desde números ni se utiliza zfill.

    ubigeo_texto = df["ubigeo"]

    longitudes_ubigeo = (
        ubigeo_texto
        .str.len()
        .value_counts(dropna=False)
        .sort_index()
    )

    print("\nLongitud de los códigos UBIGEO:")

    print(longitudes_ubigeo.to_string())

    print("\nCantidad de UBIGEO diferentes:")

    print(
        df["ubigeo"].nunique(dropna=True)
    )

    print("\nCantidad de DIRESA diferentes:")

    print(
        df["diresa"].nunique(dropna=True)
    )

    # Comprobar si un mismo UBIGEO aparece asociado
    # a más de un departamento, provincia o distrito.

    consistencia_ubigeo = (
        df.groupby("ubigeo", dropna=False)
        .agg(
            departamentos=("departamento", "nunique"),
            provincias=("provincia", "nunique"),
            distritos=("distrito", "nunique"),
            registros=("ubigeo", "size")
        )
        .reset_index()
    )

    ubigeos_inconsistentes = consistencia_ubigeo[
        (consistencia_ubigeo["departamentos"] > 1) |
        (consistencia_ubigeo["provincias"] > 1) |
        (consistencia_ubigeo["distritos"] > 1)
    ].copy()

    print(
        "\nUBIGEO asociados a más de un nombre geográfico: "
        f"{len(ubigeos_inconsistentes):,}"
    )

    print(
        ubigeos_inconsistentes.head(30).to_string(index=False)
    )

    guardar_csv(
        consistencia_ubigeo,
        "auditoria_ubigeo.csv"
    )

    guardar_csv(
        ubigeos_inconsistentes,
        "ubigeos_inconsistentes.csv"
    )

    secciones.append(
        "AUDITORÍA GEOGRÁFICA\n"
        "Longitudes de UBIGEO:\n"
        + longitudes_ubigeo.to_string()
        + f"\n\nUBIGEO inconsistentes: {len(ubigeos_inconsistentes)}"
    )


    # ======================================================
    # 8. AUDITORÍA DE CARACTERES
    # ======================================================

    print("\n" + "=" * 70)
    print("5. AUDITORÍA DE CARACTERES ESPECIALES")
    print("=" * 70)

    columnas_texto = df.select_dtypes(
        include=["object", "string"]
    ).columns

    caracteres_sospechosos = {}

    for columna in columnas_texto:

        cantidad = (
            df[columna]
            .str.contains(
                "\ufffd",
                regex=False,
                na=False
            )
            .sum()
        )

        if cantidad > 0:

            caracteres_sospechosos[columna] = int(
                cantidad
            )

    if caracteres_sospechosos:

        print("Se encontraron caracteres de reemplazo:")

        for columna, cantidad in caracteres_sospechosos.items():

            print(f"{columna}: {cantidad}")

    else:

        print(
            "No se encontraron caracteres U+FFFD "
            "en las columnas de texto."
        )

    secciones.append(
        "AUDITORÍA DE CARACTERES\n"
        + (
            str(caracteres_sospechosos)
            if caracteres_sospechosos
            else "No se encontraron caracteres U+FFFD."
        )
    )


    # ======================================================
    # 9. REPORTE FINAL
    # ======================================================

    reporte = (
        "EPIDEMIA DATA AI\n"
        "REPORTE DE AUDITORÍA DE ANOMALÍAS\n\n"
        + "\n\n".join(secciones)
        + "\n\nNOTA: Esta auditoría no modifica ni elimina registros."
    )

    ruta_reporte = (
        REPORT_DIR / "auditoria_anomalias.txt"
    )

    with open(
        ruta_reporte,
        "w",
        encoding="utf-8"
    ) as archivo:

        archivo.write(reporte)

    print("\n" + "=" * 70)
    print("AUDITORÍA FINALIZADA")
    print("=" * 70)

    print(f"Reporte general: {ruta_reporte}")


# ==========================================================
# 10. EJECUCIÓN
# ==========================================================

if __name__ == "__main__":
    auditar()

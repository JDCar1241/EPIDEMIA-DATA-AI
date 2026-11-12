
from pathlib import Path
import pandas as pd

# ============================================================
# LIMPIEZA GEOGRAFICA CONTROLADA
# Dataset de vigilancia epidemiologica del dengue
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ORIGINAL = (
    BASE_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

ARCHIVO_PROCESADO = (
    BASE_DIR
    / "data"
    / "processed"
    / "dengue_geografia_limpia.csv"
)

ARCHIVO_LOG = (
    BASE_DIR
    / "data"
    / "reports"
    / "registro_correcciones_geograficas.csv"
)

# ============================================================
# 1. EQUIVALENCIAS VERIFICADAS
# ============================================================

CORRECCIONES_PROVINCIAS = [
    {
        "departamento": "LAMBAYEQUE",
        "codigo_provincial": "1402",
        "original": "FERRE�AFE",
        "oficial": "FERREÑAFE",
        "esperados": 6479,
    },
    {
        "departamento": "LIMA",
        "codigo_provincial": "1505",
        "original": "CA�ETE",
        "oficial": "CAÑETE",
        "esperados": 5976,
    },
    {
        "departamento": "LORETO",
        "codigo_provincial": "1607",
        "original": "DATEM DEL MARA�ON",
        "oficial": "DATEM DEL MARAÑÓN",
        "esperados": 4592,
    },
    {
        "departamento": "HUANUCO",
        "codigo_provincial": "1007",
        "original": "MARA�ON",
        "oficial": "MARAÑÓN",
        "esperados": 95,
    },
]

CORRECCIONES_DISTRITOS = [
    {
        "departamento": "PIURA",
        "provincia": "TALARA",
        "ubigeo": "200701",
        "original": "PARI�AS",
        "oficial": "PARIÑAS",
        "esperados": 17969,
    },
    {
        "departamento": "ICA",
        "provincia": "ICA",
        "ubigeo": "110102",
        "original": "LA TINGUI�A",
        "oficial": "LA TINGUIÑA",
        "esperados": 3924,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "CHICLAYO",
        "ubigeo": "140115",
        "original": "SA�A",
        "oficial": "SAÑA",
        "esperados": 861,
    },
    {
        "departamento": "MADRE DE DIOS",
        "provincia": "TAHUAMANU",
        "ubigeo": "170301",
        "original": "I�APARI",
        "oficial": "IÑAPARI",
        "esperados": 564,
    },
    {
        "departamento": "LIMA",
        "provincia": "LIMA",
        "ubigeo": "150105",
        "original": "BRE�A",
        "oficial": "BREÑA",
        "esperados": 378,
    },
    {
        "departamento": "SAN MARTIN",
        "provincia": "LAMAS",
        "ubigeo": "220505",
        "original": "CU�UMBUQUI",
        "oficial": "CUÑUMBUQUI",
        "esperados": 110,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "FERRE�AFE",
        "ubigeo": "140201",
        "original": "FERRE�AFE",
        "oficial": "FERREÑAFE",
        "esperados": 3942,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "FERRE�AFE",
        "ubigeo": "140202",
        "original": "CA�ARIS",
        "oficial": "CAÑARIS",
        "esperados": 1,
    },
    {
        "departamento": "LIMA",
        "provincia": "CA�ETE",
        "ubigeo": "150501",
        "original": "SAN VICENTE DE CA�ETE",
        "oficial": "SAN VICENTE DE CAÑETE",
        "esperados": 498,
    },
    {
        "departamento": "LIMA",
        "provincia": "CA�ETE",
        "ubigeo": "150516",
        "original": "ZU�IGA",
        "oficial": "ZÚÑIGA",
        "esperados": 2,
    },
    {
        "departamento": "ANCASH",
        "provincia": "SANTA",
        "ubigeo": "021806",
        "original": "NEPE�A",
        "oficial": "NEPEÑA",
        "esperados": 2044,
    },
    {
        "departamento": "CUSCO",
        "provincia": "PAUCARTAMBO",
        "ubigeo": "081106",
        "original": "KOS�IPATA",
        "oficial": "KOSÑIPATA",
        "esperados": 23,
    },
]


def validar_columnas(df):
    requeridas = {
        "departamento",
        "provincia",
        "distrito",
        "localidad",
        "ubigeo",
    }

    faltantes = requeridas - set(df.columns)

    if faltantes:
        raise ValueError(
            f"Faltan columnas necesarias: {sorted(faltantes)}"
        )


def main():
    print("=" * 75)
    print("LIMPIEZA GEOGRAFICA CONTROLADA")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. Comprobar archivo original
    # --------------------------------------------------------

    if not ARCHIVO_ORIGINAL.exists():
        raise FileNotFoundError(
            f"No se encontro el dataset original: {ARCHIVO_ORIGINAL}"
        )

    print("\n1. Cargando dataset original...")

    df_original = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        dtype={"ubigeo": "string"},
        low_memory=False,
    )

    validar_columnas(df_original)

    print(f"Registros originales: {len(df_original):,}")
    print(f"Columnas originales: {len(df_original.columns)}")

    # La copia permite conservar intacto el DataFrame original.
    df_limpio = df_original.copy(deep=True)

    # Las máscaras se calculan usando los valores originales.
    mascaras_provincias = []
    mascaras_distritos = []

    # --------------------------------------------------------
    # 2. Preparar correcciones provinciales
    # --------------------------------------------------------

    print("\n2. Preparando correcciones provinciales...")

    for regla in CORRECCIONES_PROVINCIAS:
        mascara = (
            df_original["departamento"].eq(regla["departamento"])
            & df_original["provincia"].eq(regla["original"])
            & df_original["ubigeo"].str.slice(0, 4).eq(
                regla["codigo_provincial"]
            )
        )

        encontrados = int(mascara.sum())

        print(
            f'{regla["codigo_provincial"]} | '
            f'{regla["original"]} -> {regla["oficial"]} | '
            f'{encontrados:,} registros'
        )

        if encontrados != regla["esperados"]:
            raise ValueError(
                "Cantidad inesperada en provincia "
                f'{regla["codigo_provincial"]}: '
                f'esperados {regla["esperados"]}, '
                f'encontrados {encontrados}'
            )

        mascaras_provincias.append((regla, mascara))

    # --------------------------------------------------------
    # 3. Preparar correcciones distritales
    # --------------------------------------------------------

    print("\n3. Preparando correcciones distritales...")

    for regla in CORRECCIONES_DISTRITOS:
        mascara = (
            df_original["departamento"].eq(regla["departamento"])
            & df_original["provincia"].eq(regla["provincia"])
            & df_original["distrito"].eq(regla["original"])
            & df_original["ubigeo"].eq(regla["ubigeo"])
        )

        encontrados = int(mascara.sum())

        print(
            f'{regla["ubigeo"]} | '
            f'{regla["original"]} -> {regla["oficial"]} | '
            f'{encontrados:,} registros'
        )

        if encontrados != regla["esperados"]:
            raise ValueError(
                "Cantidad inesperada en distrito "
                f'{regla["ubigeo"]}: '
                f'esperados {regla["esperados"]}, '
                f'encontrados {encontrados}'
            )

        mascaras_distritos.append((regla, mascara))

    # --------------------------------------------------------
    # 4. Aplicar correcciones y registrar transformaciones
    # --------------------------------------------------------

    print("\n4. Aplicando correcciones...")

    registros_log = []

    # Primero se aplican las correcciones de provincia.
    for regla, mascara in mascaras_provincias:
        filas = df_original.index[mascara]

        for indice in filas:
            registros_log.append({
                "fila_dataset": int(indice) + 1,
                "nivel": "PROVINCIA",
                "columna": "provincia",
                "ubigeo": df_original.at[indice, "ubigeo"],
                "departamento": df_original.at[indice, "departamento"],
                "provincia_original": regla["original"],
                "distrito_original": df_original.at[indice, "distrito"],
                "valor_original": regla["original"],
                "valor_corregido": regla["oficial"],
            })

        df_limpio.loc[mascara, "provincia"] = regla["oficial"]

    # Las máscaras distritales ya fueron calculadas con los
    # valores originales, por lo que no se ven afectadas por
    # las correcciones provinciales anteriores.
    for regla, mascara in mascaras_distritos:
        filas = df_original.index[mascara]

        for indice in filas:
            registros_log.append({
                "fila_dataset": int(indice) + 1,
                "nivel": "DISTRITO",
                "columna": "distrito",
                "ubigeo": df_original.at[indice, "ubigeo"],
                "departamento": df_original.at[indice, "departamento"],
                "provincia_original": df_original.at[indice, "provincia"],
                "distrito_original": regla["original"],
                "valor_original": regla["original"],
                "valor_corregido": regla["oficial"],
            })

        df_limpio.loc[mascara, "distrito"] = regla["oficial"]

    # --------------------------------------------------------
    # 5. Verificar integridad
    # --------------------------------------------------------

    print("\n5. Verificando integridad del dataset...")

    if df_original.shape != df_limpio.shape:
        raise AssertionError(
            "La cantidad de filas o columnas cambio."
        )

    if list(df_original.columns) != list(df_limpio.columns):
        raise AssertionError(
            "El orden o los nombres de las columnas cambiaron."
        )

    if not df_original["localidad"].equals(df_limpio["localidad"]):
        raise AssertionError(
            "El campo localidad fue modificado inesperadamente."
        )

    total_provincias = sum(
        int(mascara.sum())
        for _, mascara in mascaras_provincias
    )

    total_distritos = sum(
        int(mascara.sum())
        for _, mascara in mascaras_distritos
    )

    mascara_unica = pd.Series(
        False,
        index=df_original.index,
    )

    for _, mascara in mascaras_provincias + mascaras_distritos:
        mascara_unica |= mascara

    filas_unicas = int(mascara_unica.sum())

    if total_provincias != 17142:
        raise AssertionError("El total provincial no coincide.")

    if total_distritos != 30316:
        raise AssertionError("El total distrital no coincide.")

    if filas_unicas != 43015:
        raise AssertionError("El total de filas únicas no coincide.")

    if len(registros_log) != total_provincias + total_distritos:
        raise AssertionError(
            "El registro de transformaciones está incompleto."
        )

    print(f"Filas conservadas: {len(df_limpio):,}")
    print(f"Columnas conservadas: {len(df_limpio.columns)}")
    print(f"Correcciones provinciales: {total_provincias:,}")
    print(f"Correcciones distritales: {total_distritos:,}")
    print(f"Filas únicas afectadas: {filas_unicas:,}")
    print(f"Transformaciones registradas: {len(registros_log):,}")

    # --------------------------------------------------------
    # 6. Guardar resultados
    # --------------------------------------------------------

    print("\n6. Guardando archivos...")

    ARCHIVO_PROCESADO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    ARCHIVO_LOG.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    pd.DataFrame(registros_log).to_csv(
        ARCHIVO_LOG,
        index=False,
        encoding="utf-8-sig",
    )

    df_limpio.to_csv(
        ARCHIVO_PROCESADO,
        index=False,
        encoding="utf-8-sig",
    )

    print(f"\nDataset procesado:\n{ARCHIVO_PROCESADO}")
    print(f"\nRegistro de transformaciones:\n{ARCHIVO_LOG}")

    print("\n" + "=" * 75)
    print("LIMPIEZA GEOGRAFICA FINALIZADA")
    print("=" * 75)
    print("Dataset original: SIN MODIFICACIONES")
    print("Localidades: SIN MODIFICACIONES")
    print("Filas eliminadas: 0")
    print("Columnas eliminadas: 0")
    print("Filas procesadas:", f"{len(df_limpio):,}")


if __name__ == "__main__":
    main()

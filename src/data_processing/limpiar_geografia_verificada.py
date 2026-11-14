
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

ARCHIVO_PROCESADO_TEMP = (
    BASE_DIR
    / "data"
    / "processed"
    / "dengue_geografia_limpia.tmp.csv"
)

ARCHIVO_LOG_TEMP = (
    BASE_DIR
    / "data"
    / "reports"
    / "registro_correcciones_geograficas.tmp.csv"
)


# ============================================================
# 1. ESQUEMA Y TIPOS DE DATOS
# ============================================================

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

COLUMNAS_ESPERADAS = [
    "departamento",
    "provincia",
    "distrito",
    "localidad",
    "enfermedad",
    "ano",
    "semana",
    "diagnostic",
    "tipo_dx",
    "diresa",
    "ubigeo",
    "localcod",
    "edad",
    "tipo_edad",
    "sexo",
]

TIPOS_LECTURA = {
    **{columna: "string" for columna in COLUMNAS_TEXTO},
    **{columna: "int64" for columna in COLUMNAS_NUMERICAS},
}


def validar_columnas(df):
    columnas_actuales = list(df.columns)

    if columnas_actuales != COLUMNAS_ESPERADAS:
        faltantes = sorted(
            set(COLUMNAS_ESPERADAS) - set(columnas_actuales)
        )

        adicionales = sorted(
            set(columnas_actuales) - set(COLUMNAS_ESPERADAS)
        )

        raise ValueError(
            "El esquema del dataset no coincide.\n"
            f"Columnas faltantes: {faltantes}\n"
            f"Columnas adicionales: {adicionales}\n"
            f"Orden actual: {columnas_actuales}"
        )


# ============================================================
# 2. EQUIVALENCIAS GEOGRAFICAS VERIFICADAS
# ============================================================

CORRECCIONES_PROVINCIAS = [
    {
        "departamento": "LAMBAYEQUE",
        "codigo_provincial": "1402",
        "original": "FERRE\uFFFD AFE".replace(" ", ""),
        "oficial": "FERRE\u00D1AFE",
        "esperados": 6479,
    },
    {
        "departamento": "LIMA",
        "codigo_provincial": "1505",
        "original": "CA\uFFFDETE",
        "oficial": "CA\u00D1ETE",
        "esperados": 5976,
    },
    {
        "departamento": "LORETO",
        "codigo_provincial": "1607",
        "original": "DATEM DEL MARA\uFFFDON",
        "oficial": "DATEM DEL MARA\u00D1\u00D3N",
        "esperados": 4592,
    },
    {
        "departamento": "HUANUCO",
        "codigo_provincial": "1007",
        "original": "MARA\uFFFDON",
        "oficial": "MARA\u00D1\u00D3N",
        "esperados": 95,
    },
]

CORRECCIONES_DISTRITOS = [
    {
        "departamento": "PIURA",
        "provincia": "TALARA",
        "ubigeo": "200701",
        "original": "PARI\uFFFDAS",
        "oficial": "PARI\u00D1AS",
        "esperados": 17969,
    },
    {
        "departamento": "ICA",
        "provincia": "ICA",
        "ubigeo": "110102",
        "original": "LA TINGUI\uFFFDA",
        "oficial": "LA TINGUI\u00D1A",
        "esperados": 3924,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "CHICLAYO",
        "ubigeo": "140115",
        "original": "SA\uFFFD A".replace(" ", ""),
        "oficial": "SA\u00D1A",
        "esperados": 861,
    },
    {
        "departamento": "MADRE DE DIOS",
        "provincia": "TAHUAMANU",
        "ubigeo": "170301",
        "original": "I\uFFFDAPARI",
        "oficial": "I\u00D1APARI",
        "esperados": 564,
    },
    {
        "departamento": "LIMA",
        "provincia": "LIMA",
        "ubigeo": "150105",
        "original": "BRE\uFFFD A".replace(" ", ""),
        "oficial": "BRE\u00D1A",
        "esperados": 378,
    },
    {
        "departamento": "SAN MARTIN",
        "provincia": "LAMAS",
        "ubigeo": "220505",
        "original": "CU\uFFFDUMBUQUI",
        "oficial": "CU\u00D1UMBUQUI",
        "esperados": 110,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "FERRE\uFFFD AFE".replace(" ", ""),
        "ubigeo": "140201",
        "original": "FERRE\uFFFD AFE".replace(" ", ""),
        "oficial": "FERRE\u00D1AFE",
        "esperados": 3942,
    },
    {
        "departamento": "LAMBAYEQUE",
        "provincia": "FERRE\uFFFD AFE".replace(" ", ""),
        "ubigeo": "140202",
        "original": "CA\uFFFDARIS",
        "oficial": "CA\u00D1ARIS",
        "esperados": 1,
    },
    {
        "departamento": "LIMA",
        "provincia": "CA\uFFFDETE",
        "ubigeo": "150501",
        "original": "SAN VICENTE DE CA\uFFFDETE",
        "oficial": "SAN VICENTE DE CA\u00D1ETE",
        "esperados": 498,
    },
    {
        "departamento": "LIMA",
        "provincia": "CA\uFFFDETE",
        "ubigeo": "150516",
        "original": "ZU\uFFFDIGA",
        "oficial": "Z\u00DA\u00D1IGA",
        "esperados": 2,
    },
    {
        "departamento": "ANCASH",
        "provincia": "SANTA",
        "ubigeo": "021806",
        "original": "NEPE\uFFFD A".replace(" ", ""),
        "oficial": "NEPE\u00D1A",
        "esperados": 2044,
    },
    {
        "departamento": "CUSCO",
        "provincia": "PAUCARTAMBO",
        "ubigeo": "081106",
        "original": "KOS\uFFFDIPATA",
        "oficial": "KOS\u00D1IPATA",
        "esperados": 23,
    },
]


# ============================================================
# 3. CARGA DEL DATASET
# ============================================================

def cargar_dataset():
    if not ARCHIVO_ORIGINAL.exists():
        raise FileNotFoundError(
            f"No se encontro el dataset original: {ARCHIVO_ORIGINAL}"
        )

    print("\n1. Cargando dataset original...")

    df = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        sep=",",
        dtype=TIPOS_LECTURA,
        low_memory=False,
    )

    validar_columnas(df)

    print(f"Registros originales: {len(df):,}")
    print(f"Columnas originales: {len(df.columns)}")

    print("\nTipos de datos:")
    print(df.dtypes.to_string())

    return df


# ============================================================
# 4. PREPARAR CORRECCIONES
# ============================================================

def preparar_correcciones(df_original):
    mascaras_provincias = []
    mascaras_distritos = []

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

    return mascaras_provincias, mascaras_distritos


# ============================================================
# 5. APLICAR CORRECCIONES Y CREAR LOG
# ============================================================

def aplicar_correcciones(
    df_original,
    df_limpio,
    mascaras_provincias,
    mascaras_distritos,
):
    registros_log = []

    print("\n4. Aplicando correcciones...")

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

    return registros_log


# ============================================================
# 6. VALIDAR INTEGRIDAD
# ============================================================

def validar_integridad(
    df_original,
    df_limpio,
    mascaras_provincias,
    mascaras_distritos,
    registros_log,
):
    print("\n5. Verificando integridad del dataset...")

    if df_original.shape != df_limpio.shape:
        raise AssertionError(
            "La cantidad de filas o columnas cambio."
        )

    if list(df_original.columns) != list(df_limpio.columns):
        raise AssertionError(
            "El orden o los nombres de las columnas cambiaron."
        )

    # Verificar que las columnas no autorizadas no cambiaron.
    columnas_sin_cambios = [
        columna
        for columna in COLUMNAS_ESPERADAS
        if columna not in ["provincia", "distrito"]
    ]

    for columna in columnas_sin_cambios:
        if not df_original[columna].equals(df_limpio[columna]):
            raise AssertionError(
                f"La columna {columna} fue modificada inesperadamente."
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
        raise AssertionError("El total de filas unicas no coincide.")

    if len(registros_log) != total_provincias + total_distritos:
        raise AssertionError(
            "El registro de transformaciones esta incompleto."
        )

    if not df_original["localidad"].equals(df_limpio["localidad"]):
        raise AssertionError("La columna localidad fue modificada.")

    # Verificar que DIRESA y UBIGEO siguen siendo texto.
    for columna in ["diresa", "ubigeo"]:
        if not isinstance(df_limpio[columna].dtype, pd.StringDtype):
            raise AssertionError(
                f"La columna {columna} no conserva el tipo string."
            )

    print(f"Filas conservadas: {len(df_limpio):,}")
    print(f"Columnas conservadas: {len(df_limpio.columns)}")
    print(f"Correcciones provinciales: {total_provincias:,}")
    print(f"Correcciones distritales: {total_distritos:,}")
    print(f"Filas unicas afectadas: {filas_unicas:,}")
    print(f"Transformaciones registradas: {len(registros_log):,}")

    return {
        "total_provincias": total_provincias,
        "total_distritos": total_distritos,
        "filas_unicas": filas_unicas,
    }


# ============================================================
# 7. GUARDAR RESULTADOS
# ============================================================

def guardar_resultados(df_limpio, registros_log):
    print("\n6. Guardando archivos...")

    ARCHIVO_PROCESADO.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    ARCHIVO_LOG.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Guardar primero en archivos temporales.
    # El resultado anterior permanece intacto si ocurre un error.
    df_limpio.to_csv(
        ARCHIVO_PROCESADO_TEMP,
        index=False,
        encoding="utf-8-sig",
    )

    pd.DataFrame(registros_log).to_csv(
        ARCHIVO_LOG_TEMP,
        index=False,
        encoding="utf-8-sig",
    )

    # Reemplazar los resultados anteriores solo después de
    # completar correctamente las dos escrituras.
    ARCHIVO_LOG_TEMP.replace(ARCHIVO_LOG)
    ARCHIVO_PROCESADO_TEMP.replace(ARCHIVO_PROCESADO)

    print(f"\nDataset procesado:\n{ARCHIVO_PROCESADO}")
    print(f"\nRegistro de transformaciones:\n{ARCHIVO_LOG}")


# ============================================================
# 8. PROCESO PRINCIPAL
# ============================================================

def main():
    print("=" * 75)
    print("LIMPIEZA GEOGRAFICA CONTROLADA")
    print("=" * 75)

    df_original = cargar_dataset()

    # Copia independiente. El archivo original nunca se modifica.
    df_limpio = df_original.copy(deep=True)

    mascaras_provincias, mascaras_distritos = (
        preparar_correcciones(df_original)
    )

    registros_log = aplicar_correcciones(
        df_original,
        df_limpio,
        mascaras_provincias,
        mascaras_distritos,
    )

    resumen = validar_integridad(
        df_original,
        df_limpio,
        mascaras_provincias,
        mascaras_distritos,
        registros_log,
    )

    guardar_resultados(
        df_limpio,
        registros_log,
    )

    print("\n" + "=" * 75)
    print("LIMPIEZA GEOGRAFICA FINALIZADA")
    print("=" * 75)

    print("Dataset original: SIN MODIFICACIONES")
    print("Columnas de texto: PRESERVADAS")
    print("DIRESA: PRESERVADA COMO TEXTO")
    print("UBIGEO: PRESERVADO COMO TEXTO")
    print("Localidades: SIN MODIFICACIONES")
    print("Filas eliminadas: 0")
    print("Columnas eliminadas: 0")
    print(f"Filas procesadas: {len(df_limpio):,}")
    print(f"Correcciones provinciales: {resumen['total_provincias']:,}")
    print(f"Correcciones distritales: {resumen['total_distritos']:,}")
    print(f"Filas unicas afectadas: {resumen['filas_unicas']:,}")


if __name__ == "__main__":
    main()


from pathlib import Path
import pandas as pd


# ============================================================
# CONFIGURACIÓN
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"

ARCHIVO_POSICIONES = (
    REPORT_DIR / "posiciones_duplicados.csv"
)

ARCHIVO_RESUMEN = (
    REPORT_DIR / "resumen_posiciones_duplicados.csv"
)

ARCHIVO_EJEMPLOS = (
    REPORT_DIR / "ejemplos_grupos_duplicados.csv"
)

COLUMNAS_ANALISIS = [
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
    "sexo"
]


# ============================================================
# CARGAR DATASET
# ============================================================

def cargar_dataset():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {CSV_PATH}"
        )

    print("Cargando dataset original...")

    df = pd.read_csv(
        CSV_PATH,
        encoding="utf-8-sig",
        low_memory=False
    )

    if list(df.columns) != COLUMNAS_ANALISIS:
        raise ValueError(
            "Las columnas del dataset no coinciden "
            "con las columnas esperadas."
        )

    # Posición física de cada registro de datos.
    # La primera fila de datos tiene posición 1.
    df["fila_dataset"] = range(1, len(df) + 1)

    print(f"Registros cargados: {len(df):,}")

    return df


# ============================================================
# IDENTIFICAR POSICIONES DUPLICADAS
# ============================================================

def obtener_posiciones(df):

    print("\nIDENTIFICANDO POSICIONES DUPLICADAS")
    print("=" * 75)

    mascara = df.duplicated(
        subset=COLUMNAS_ANALISIS,
        keep=False
    )

    duplicados = df.loc[mascara].copy()

    # Ordenar por todas las columnas para identificar
    # las apariciones de cada combinación idéntica.
    duplicados = duplicados.sort_values(
        COLUMNAS_ANALISIS + ["fila_dataset"]
    )

    # Numerar los grupos de filas idénticas.
    duplicados["grupo_duplicado"] = (
        duplicados
        .groupby(
            COLUMNAS_ANALISIS,
            dropna=False,
            sort=False
        )
        .ngroup()
        + 1
    )

    # Calcular posición anterior y distancia.
    duplicados["posicion_anterior"] = (
        duplicados
        .groupby("grupo_duplicado")["fila_dataset"]
        .shift(1)
    )

    duplicados["distancia_filas"] = (
        duplicados["fila_dataset"]
        - duplicados["posicion_anterior"]
    )

    print(
        "Filas pertenecientes a grupos duplicados:",
        f"{len(duplicados):,}"
    )

    print(
        "Grupos duplicados:",
        f"{duplicados['grupo_duplicado'].nunique():,}"
    )

    return duplicados


# ============================================================
# RESUMEN DE DISTANCIAS
# ============================================================

def calcular_resumen(duplicados):

    print("\nCALCULANDO DISTANCIAS ENTRE APARICIONES")
    print("=" * 75)

    resumen = (
        duplicados
        .groupby("grupo_duplicado")
        .agg(
            ano=("ano", "first"),
            departamento=("departamento", "first"),
            provincia=("provincia", "first"),
            distrito=("distrito", "first"),
            repeticiones=("fila_dataset", "size"),
            primera_fila=("fila_dataset", "min"),
            ultima_fila=("fila_dataset", "max"),
            distancia_total=("fila_dataset", lambda x: x.max() - x.min()),
            distancia_promedio=("distancia_filas", "mean"),
            distancia_minima=("distancia_filas", "min"),
            distancia_maxima=("distancia_filas", "max")
        )
        .reset_index()
    )

    resumen["distancia_promedio"] = (
        resumen["distancia_promedio"].round(2)
    )

    resumen = resumen.sort_values(
        ["repeticiones", "distancia_total"],
        ascending=[False, False]
    )

    print("\nESTADÍSTICAS GENERALES")

    print(
        "Grupos analizados:",
        f"{len(resumen):,}"
    )

    print(
        "Distancia promedio entre apariciones:",
        f"{resumen['distancia_promedio'].mean():,.2f}"
    )

    print(
        "Distancia máxima entre primera y última aparición:",
        f"{resumen['distancia_total'].max():,}"
    )

    print("\n20 GRUPOS CON MAYOR NÚMERO DE REPETICIONES")

    print(
        resumen.head(20).to_string(index=False)
    )

    return resumen


# ============================================================
# GUARDAR EJEMPLOS
# ============================================================

def guardar_ejemplos(duplicados):

    grupos_ejemplo = (
        duplicados
        .groupby("grupo_duplicado")["fila_dataset"]
        .size()
        .sort_values(ascending=False)
        .head(100)
        .index
    )

    ejemplos = duplicados[
        duplicados["grupo_duplicado"].isin(grupos_ejemplo)
    ].copy()

    return ejemplos


# ============================================================
# GUARDAR INFORMES
# ============================================================

def guardar_informes(duplicados, resumen, ejemplos):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    duplicados.to_csv(
        ARCHIVO_POSICIONES,
        index=False,
        encoding="utf-8-sig"
    )

    resumen.to_csv(
        ARCHIVO_RESUMEN,
        index=False,
        encoding="utf-8-sig"
    )

    ejemplos.to_csv(
        ARCHIVO_EJEMPLOS,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nINFORMES GENERADOS")
    print("=" * 75)

    print(ARCHIVO_POSICIONES)
    print(ARCHIVO_RESUMEN)
    print(ARCHIVO_EJEMPLOS)


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 75)
    print("AUDITORÍA DE POSICIONES DE DUPLICADOS")
    print("=" * 75)

    df = cargar_dataset()

    duplicados = obtener_posiciones(df)

    resumen = calcular_resumen(duplicados)

    ejemplos = guardar_ejemplos(duplicados)

    guardar_informes(
        duplicados,
        resumen,
        ejemplos
    )

    print("\nPROCESO FINALIZADO")
    print("=" * 75)

    print("Dataset original sin modificaciones.")
    print("No se eliminaron registros.")
    print("No se corrigieron valores.")


if __name__ == "__main__":
    main()

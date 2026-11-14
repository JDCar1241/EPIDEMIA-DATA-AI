
"""
EPIDEMIA DATA AI
Módulo: Inspección y exploración del dataset de dengue
Responsable: Integrante 2

Este programa inspecciona el CSV original sin modificarlo.
"""

from pathlib import Path
import csv
import sys
import pandas as pd


# ==========================================================
# 1. CONFIGURACIÓN DE RUTAS
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORT_DIR = ROOT_DIR / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# 2. FUNCIONES AUXILIARES
# ==========================================================

def detectar_formato(ruta):
    """Detecta la codificación y el separador del CSV."""

    codificaciones = ["utf-8-sig", "cp1252", "latin1"]

    for encoding in codificaciones:
        try:
            with open(ruta, "r", encoding=encoding, newline="") as archivo:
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

    raise ValueError("No se pudo detectar la codificación del CSV.")


def guardar_reporte(nombre, contenido):
    """Guarda un reporte de texto."""

    ruta = REPORT_DIR / nombre

    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(contenido)

    print(f"Reporte guardado: {ruta}")


# ==========================================================
# 3. VERIFICAR ARCHIVO
# ==========================================================

def inspeccionar_dataset():

    print("\n" + "=" * 65)
    print("EPIDEMIA DATA AI - INSPECCIÓN DEL DATASET")
    print("=" * 65)

    if not CSV_PATH.exists():
        print("\nERROR: No se encontró el archivo CSV.")
        print(f"Ruta buscada: {CSV_PATH}")
        return

    # Información física del archivo
    tamano_bytes = CSV_PATH.stat().st_size
    tamano_mb = tamano_bytes / (1024 ** 2)
    tamano_gb = tamano_bytes / (1024 ** 3)

    print("\n1. INFORMACIÓN DEL ARCHIVO")
    print("-" * 65)
    print(f"Nombre: {CSV_PATH.name}")
    print(f"Tamaño: {tamano_bytes:,} bytes")
    print(f"Tamaño: {tamano_mb:.2f} MiB")
    print(f"Tamaño: {tamano_gb:.4f} GiB")

    # Detectar formato
    encoding, separador = detectar_formato(CSV_PATH)

    print(f"Codificación detectada: {encoding}")
    print(f"Separador detectado: {repr(separador)}")

    # ======================================================
    # 4. CARGAR DATASET
    # ======================================================

    print("\n2. CARGANDO DATASET...")
    print("Esto puede tardar dependiendo del equipo.")

    try:
        df = pd.read_csv(
            CSV_PATH,
            encoding=encoding,
            sep=separador,
            low_memory=False
        )

    except Exception as error:
        print(f"\nERROR AL LEER EL CSV: {error}")
        return

    print("Dataset cargado correctamente.")

    # ======================================================
    # 5. DIMENSIONES
    # ======================================================

    filas, columnas = df.shape

    print("\n3. DIMENSIONES DEL DATASET")
    print("-" * 65)
    print(f"Total de filas: {filas:,}")
    print(f"Total de columnas: {columnas:,}")

    # ======================================================
    # 6. TIPOS Y MEMORIA
    # ======================================================

    memoria_bytes = df.memory_usage(deep=True).sum()
    memoria_mb = memoria_bytes / (1024 ** 2)

    print("\n4. TIPOS DE DATOS")
    print("-" * 65)
    print(df.dtypes.to_string())

    print(f"\nMemoria utilizada: {memoria_mb:.2f} MiB")

    # ======================================================
    # 7. PRIMEROS Y ÚLTIMOS REGISTROS
    # ======================================================

    print("\n5. PRIMEROS 10 REGISTROS")
    print("-" * 65)
    print(df.head(10).to_string(index=False))

    print("\n6. ÚLTIMOS 10 REGISTROS")
    print("-" * 65)
    print(df.tail(10).to_string(index=False))

    print("\n7. MUESTRA ALEATORIA")
    print("-" * 65)

    if len(df) > 0:
        print(
            df.sample(
                n=min(10, len(df)),
                random_state=42
            ).to_string(index=False)
        )

    # ======================================================
    # 8. VALORES NULOS
    # ======================================================

    print("\n8. ANÁLISIS DE VALORES NULOS")
    print("-" * 65)

    nulos = df.isnull().sum()

    porcentaje_nulos = (
        (nulos / len(df)) * 100
        if len(df) > 0
        else nulos.astype(float)
    )

    reporte_nulos = pd.DataFrame({
        "columna": df.columns,
        "valores_nulos": nulos.values,
        "porcentaje_nulos": porcentaje_nulos.values
    })

    reporte_nulos = reporte_nulos.sort_values(
        by="valores_nulos",
        ascending=False
    )

    print(reporte_nulos.to_string(index=False))

    reporte_nulos.to_csv(
        REPORT_DIR / "nulos_por_columna.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # ======================================================
    # 9. DUPLICADOS
    # ======================================================

    print("\n9. ANÁLISIS DE DUPLICADOS")
    print("-" * 65)

    duplicados = int(df.duplicated().sum())

    porcentaje_duplicados = (
        duplicados / len(df) * 100
        if len(df) > 0
        else 0
    )

    print(f"Registros duplicados exactos: {duplicados:,}")
    print(f"Porcentaje: {porcentaje_duplicados:.2f}%")

    # ======================================================
    # 10. VALORES ÚNICOS
    # ======================================================

    print("\n10. VALORES ÚNICOS POR COLUMNA")
    print("-" * 65)

    valores_unicos = pd.DataFrame({
        "columna": df.columns,
        "valores_unicos": [
            df[col].nunique(dropna=True)
            for col in df.columns
        ]
    })

    print(valores_unicos.to_string(index=False))

    valores_unicos.to_csv(
        REPORT_DIR / "valores_unicos.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # ======================================================
    # 11. ESTADÍSTICAS NUMÉRICAS
    # ======================================================

    print("\n11. ESTADÍSTICAS DE VARIABLES NUMÉRICAS")
    print("-" * 65)

    numericas = df.select_dtypes(include="number")

    if not numericas.empty:
        print(numericas.describe().to_string())
    else:
        print("No se encontraron columnas numéricas.")

    # ======================================================
    # 12. FRECUENCIAS DE VARIABLES CATEGÓRICAS
    # ======================================================

    print("\n12. DISTRIBUCIÓN DE VARIABLES CATEGÓRICAS")
    print("-" * 65)

    categoricas = df.select_dtypes(
        include=["object", "category", "string"]
    )

    for columna in categoricas.columns:

        print(f"\nColumna: {columna}")

        print(
            df[columna]
            .value_counts(dropna=False)
            .head(15)
            .to_string()
        )

    # ======================================================
    # 13. REPORTE GENERAL
    # ======================================================

    reporte = f"""
EPIDEMIA DATA AI
REPORTE INICIAL DE INSPECCIÓN DEL DATASET

Archivo: {CSV_PATH.name}
Tamaño: {tamano_bytes} bytes
Tamaño MiB: {tamano_mb:.2f}
Codificación: {encoding}
Separador: {repr(separador)}

TOTAL DE REGISTROS: {filas}
TOTAL DE COLUMNAS: {columnas}
MEMORIA UTILIZADA: {memoria_mb:.2f} MiB

REGISTROS DUPLICADOS EXACTOS: {duplicados}
PORCENTAJE DE DUPLICADOS: {porcentaje_duplicados:.2f}%

TIPOS DE DATOS:
{df.dtypes.to_string()}

VALORES NULOS:
{reporte_nulos.to_string(index=False)}

ESTADÍSTICAS NUMÉRICAS:
{numericas.describe().to_string() if not numericas.empty else "Sin columnas numéricas."}

NOTA:
Este reporte corresponde a una inspección inicial.
No se han eliminado ni modificado registros.
"""

    guardar_reporte(
        "inspeccion_dataset.txt",
        reporte
    )

    print("\n" + "=" * 65)
    print("INSPECCIÓN FINALIZADA CORRECTAMENTE")
    print("=" * 65)

    print("\nArchivos generados:")
    print("- data/reports/inspeccion_dataset.txt")
    print("- data/reports/nulos_por_columna.csv")
    print("- data/reports/valores_unicos.csv")


# ==========================================================
# 14. EJECUCIÓN PRINCIPAL
# ==========================================================

if __name__ == "__main__":
    try:
        inspeccionar_dataset()
    except KeyboardInterrupt:
        print("\nInspección cancelada por el usuario.")
        sys.exit(1)
    except Exception as error:
        print(f"\nERROR INESPERADO: {error}")
        raise

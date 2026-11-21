
from pathlib import Path
import pandas as pd


# ============================================================
# CONFIGURACION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARCHIVO_ORIGINAL = (
    BASE_DIR
    / "data"
    / "raw"
    / "datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

DIRECTORIO_REPORTES = BASE_DIR / "data" / "reports"

ARCHIVO_REPORTE = (
    DIRECTORIO_REPORTES
    / "correcciones_geograficas_verificadas.csv"
)


# ============================================================
# EQUIVALENCIAS VERIFICADAS CON EL CATALOGO DEL INEI
# ============================================================

CORRECCIONES_DISTRITOS = [
    {"ubigeo": "200701", "departamento": "PIURA", "provincia": "TALARA",
     "original": "PARI�AS", "oficial": "PARIÑAS"},

    {"ubigeo": "110102", "departamento": "ICA", "provincia": "ICA",
     "original": "LA TINGUI�A", "oficial": "LA TINGUIÑA"},

    {"ubigeo": "140115", "departamento": "LAMBAYEQUE", "provincia": "CHICLAYO",
     "original": "SA�A", "oficial": "SAÑA"},

    {"ubigeo": "170301", "departamento": "MADRE DE DIOS", "provincia": "TAHUAMANU",
     "original": "I�APARI", "oficial": "IÑAPARI"},

    {"ubigeo": "150105", "departamento": "LIMA", "provincia": "LIMA",
     "original": "BRE�A", "oficial": "BREÑA"},

    {"ubigeo": "220505", "departamento": "SAN MARTIN", "provincia": "LAMAS",
     "original": "CU�UMBUQUI", "oficial": "CUÑUMBUQUI"},

    {"ubigeo": "140201", "departamento": "LAMBAYEQUE", "provincia": "FERRE�AFE",
     "original": "FERRE�AFE", "oficial": "FERREÑAFE"},

    {"ubigeo": "140202", "departamento": "LAMBAYEQUE", "provincia": "FERRE�AFE",
     "original": "CA�ARIS", "oficial": "CAÑARIS"},

    {"ubigeo": "150501", "departamento": "LIMA", "provincia": "CA�ETE",
     "original": "SAN VICENTE DE CA�ETE", "oficial": "SAN VICENTE DE CAÑETE"},

    {"ubigeo": "150516", "departamento": "LIMA", "provincia": "CA�ETE",
     "original": "ZU�IGA", "oficial": "ZÚÑIGA"},

    {"ubigeo": "021806", "departamento": "ANCASH", "provincia": "SANTA",
     "original": "NEPE�A", "oficial": "NEPEÑA"},

    {"ubigeo": "081106", "departamento": "CUSCO", "provincia": "PAUCARTAMBO",
     "original": "KOS�IPATA", "oficial": "KOSÑIPATA"},
]

CORRECCIONES_PROVINCIAS = [
    {"codigo": "1402", "departamento": "LAMBAYEQUE",
     "original": "FERRE�AFE", "oficial": "FERREÑAFE"},

    {"codigo": "1505", "departamento": "LIMA",
     "original": "CA�ETE", "oficial": "CAÑETE"},

    {"codigo": "1007", "departamento": "HUANUCO",
     "original": "MARA�ON", "oficial": "MARAÑÓN"},

    {"codigo": "1607", "departamento": "LORETO",
     "original": "DATEM DEL MARA�ON", "oficial": "DATEM DEL MARAÑÓN"},
]


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def normalizar_texto(serie):
    return serie.astype("string").str.strip().str.upper()


def validar_archivos():
    if not ARCHIVO_ORIGINAL.exists():
        raise FileNotFoundError(
            f"No se encontró el dataset: {ARCHIVO_ORIGINAL}"
        )

    DIRECTORIO_REPORTES.mkdir(parents=True, exist_ok=True)


# ============================================================
# PROCESO PRINCIPAL
# ============================================================

def main():

    print("=" * 75)
    print("VALIDACION DE CORRECCIONES GEOGRAFICAS VERIFICADAS")
    print("=" * 75)

    validar_archivos()

    print("\n1. Cargando dataset original...")

    df = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        dtype={"ubigeo": "string"},
        low_memory=False,
    )

    print(f"Registros cargados: {len(df):,}")

    departamento = normalizar_texto(df["departamento"])
    provincia = normalizar_texto(df["provincia"])
    distrito = normalizar_texto(df["distrito"])
    ubigeo = df["ubigeo"].astype("string").str.strip()

    resultados = []

    # Máscara acumulada: cada fila se cuenta una sola vez.
    mascara_geografica_afectada = pd.Series(
        False,
        index=df.index,
    )

    # --------------------------------------------------------
    # VALIDACION DE DISTRITOS
    # --------------------------------------------------------

    print("\n2. Validando nombres de distritos...")

    for item in CORRECCIONES_DISTRITOS:

        mascara = (
            (ubigeo == item["ubigeo"])
            & (departamento == item["departamento"])
            & (provincia == item["provincia"])
            & (distrito == item["original"])
        )

        cantidad = int(mascara.sum())
        mascara_geografica_afectada |= mascara

        resultados.append({
            "nivel": "DISTRITO",
            "codigo": item["ubigeo"],
            "departamento": item["departamento"],
            "provincia_original": item["provincia"],
            "nombre_original": item["original"],
            "nombre_oficial": item["oficial"],
            "registros_afectados": cantidad,
            "estado": "ENCONTRADO" if cantidad > 0 else "SIN_COINCIDENCIAS",
        })

        print(
            f'{item["ubigeo"]} | '
            f'{item["original"]} -> {item["oficial"]} | '
            f'{cantidad:,} registros'
        )

    # --------------------------------------------------------
    # VALIDACION DE PROVINCIAS
    # --------------------------------------------------------

    print("\n3. Validando nombres de provincias...")

    codigo_provincia = ubigeo.str.slice(0, 4)

    for item in CORRECCIONES_PROVINCIAS:

        mascara = (
            (codigo_provincia == item["codigo"])
            & (departamento == item["departamento"])
            & (provincia == item["original"])
        )

        cantidad = int(mascara.sum())
        mascara_geografica_afectada |= mascara

        resultados.append({
            "nivel": "PROVINCIA",
            "codigo": item["codigo"],
            "departamento": item["departamento"],
            "provincia_original": item["original"],
            "nombre_original": item["original"],
            "nombre_oficial": item["oficial"],
            "registros_afectados": cantidad,
            "estado": "ENCONTRADO" if cantidad > 0 else "SIN_COINCIDENCIAS",
        })

        print(
            f'{item["codigo"]} | '
            f'{item["original"]} -> {item["oficial"]} | '
            f'{cantidad:,} registros'
        )

    # --------------------------------------------------------
    # CALCULO DE FILAS UNICAS
    # --------------------------------------------------------

    filas_unicas_afectadas = int(
        mascara_geografica_afectada.sum()
    )

    # --------------------------------------------------------
    # EXPORTACION DEL REPORTE
    # --------------------------------------------------------

    reporte = pd.DataFrame(resultados)

    reporte.to_csv(
        ARCHIVO_REPORTE,
        index=False,
        encoding="utf-8-sig",
    )

    encontrados = int(
        (reporte["estado"] == "ENCONTRADO").sum()
    )

    sin_coincidencias = int(
        (reporte["estado"] == "SIN_COINCIDENCIAS").sum()
    )

    total_distritos = int(
        reporte.loc[
            reporte["nivel"] == "DISTRITO",
            "registros_afectados",
        ].sum()
    )

    total_provincias = int(
        reporte.loc[
            reporte["nivel"] == "PROVINCIA",
            "registros_afectados",
        ].sum()
    )

    print("\n4. RESUMEN")
    print("=" * 75)
    print(f"Equivalencias evaluadas: {len(reporte)}")
    print(f"Equivalencias encontradas: {encontrados}")
    print(f"Sin coincidencias: {sin_coincidencias}")
    print(f"Registros asociados a distritos: {total_distritos:,}")
    print(f"Registros asociados a provincias: {total_provincias:,}")
    print(
        "Filas únicas afectadas: "
        f"{filas_unicas_afectadas:,}"
    )

    print("\nReporte generado:")
    print(ARCHIVO_REPORTE)

    print("\nEl dataset original NO fue modificado.")
    print("=" * 75)


if __name__ == "__main__":
    main()

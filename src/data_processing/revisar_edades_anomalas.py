
from pathlib import Path
import pandas as pd

ARCHIVO_ORIGINAL = Path(
    "data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

CARPETA_REPORTES = Path("data/reports")
CARPETA_REPORTES.mkdir(parents=True, exist_ok=True)

COLUMNAS_CLAVE = [
    "departamento",
    "provincia",
    "distrito",
    "ano"
]


def main():
    print("=" * 75)
    print("ANALISIS CONTEXTUAL DE EDADES ANOMALAS")
    print("=" * 75)

    print("\n1. Cargando dataset original...")

    df = pd.read_csv(
        ARCHIVO_ORIGINAL,
        encoding="utf-8-sig",
        dtype={
            "departamento": "string",
            "provincia": "string",
            "distrito": "string",
            "ubigeo": "string",
            "localcod": "string",
            "diresa": "string",
            "tipo_edad": "string"
        }
    )

    # Identificar la posición de cada registro en el CSV original.
    df.insert(0, "fila_dataset", df.index + 2)

    print(f"Registros cargados: {len(df):,}")

    print("\n2. Identificando edades anómalas...")

    anomalias = df[
        (df["tipo_edad"] == "A") &
        (df["edad"] > 120)
    ].copy()

    print(f"Edades anómalas encontradas: {len(anomalias)}")

    if anomalias.empty:
        print("No se encontraron edades anómalas.")
        return

    # Obtener las combinaciones geográficas y temporales afectadas.
    claves = anomalias[COLUMNAS_CLAVE].drop_duplicates()

    # Recuperar todos los registros de esos mismos distritos y años.
    contexto = df.merge(
        claves,
        on=COLUMNAS_CLAVE,
        how="inner"
    )

    print("\n3. Calculando estadísticas de contexto...")

    resumen = (
        contexto[contexto["tipo_edad"] == "A"]
        .groupby(COLUMNAS_CLAVE, dropna=False)
        .agg(
            total_registros=("edad", "size"),
            edad_minima=("edad", "min"),
            edad_mediana=("edad", "median"),
            percentil_95=("edad", lambda x: x.quantile(0.95)),
            percentil_99=("edad", lambda x: x.quantile(0.99)),
            edad_maxima=("edad", "max"),
            registros_mayores_120=("edad", lambda x: (x > 120).sum()),
            registros_hasta_120=("edad", lambda x: (x <= 120).sum())
        )
        .reset_index()
    )

    print("\n4. Resumen por distrito y año:")
    print(resumen.to_string(index=False))

    print("\n5. Registros anómalos identificados:")

    columnas = [
        "fila_dataset",
        "departamento",
        "provincia",
        "distrito",
        "localidad",
        "ano",
        "semana",
        "edad",
        "tipo_edad",
        "sexo",
        "ubigeo"
    ]

    print(anomalias[columnas].to_string(index=False))

    # Guardar resultados para documentar la investigación.
    archivo_resumen = CARPETA_REPORTES / "contexto_edades_anomalas.csv"
    archivo_detalle = CARPETA_REPORTES / "detalle_edades_anomalas.csv"

    resumen.to_csv(archivo_resumen, index=False, encoding="utf-8-sig")
    anomalias[columnas].to_csv(
        archivo_detalle,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n6. Reportes generados:")
    print(archivo_resumen)
    print(archivo_detalle)

    print("\nNo se modifico ni elimino ningun registro del dataset original.")


if __name__ == "__main__":
    main()

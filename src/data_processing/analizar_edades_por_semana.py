
from pathlib import Path
import pandas as pd

ARCHIVO = Path(
    "data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv"
)

REPORTES = Path("data/reports")
REPORTES.mkdir(parents=True, exist_ok=True)

CLAVES = [
    "departamento",
    "provincia",
    "distrito",
    "ano",
    "semana"
]


def main():
    print("=" * 75)
    print("ANALISIS DE EDADES POR SEMANA EPIDEMIOLOGICA")
    print("=" * 75)

    print("\n1. Cargando dataset...")

    df = pd.read_csv(
        ARCHIVO,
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

    anomalos = df[
        (df["tipo_edad"] == "A") &
        (df["edad"] > 120)
    ].copy()

    print(f"Registros originales: {len(df):,}")
    print(f"Edades anómalas: {len(anomalos)}")

    print("\n2. Identificando semanas afectadas...")

    semanas = anomalos[CLAVES].drop_duplicates()

    contexto = df.merge(
        semanas,
        on=CLAVES,
        how="inner"
    )

    adultos = contexto[
        contexto["tipo_edad"] == "A"
    ].copy()

    # Estadísticas de referencia sin incluir edades sospechosas.
    adultos_validos = adultos[
        adultos["edad"].between(0, 120)
    ]

    resumen = (
        adultos_validos
        .groupby(CLAVES, dropna=False)
        .agg(
            registros_validos=("edad", "size"),
            edad_minima=("edad", "min"),
            edad_mediana=("edad", "median"),
            percentil_95=("edad", lambda x: x.quantile(0.95)),
            percentil_99=("edad", lambda x: x.quantile(0.99)),
            edad_maxima_valida=("edad", "max")
        )
        .reset_index()
    )

    conteo_anomalias = (
        anomalos
        .groupby(CLAVES, dropna=False)
        .size()
        .reset_index(name="edades_anomalas")
    )

    resultado = resumen.merge(
        conteo_anomalias,
        on=CLAVES,
        how="outer"
    )

    resultado["edades_anomalas"] = (
        resultado["edades_anomalas"].fillna(0).astype(int)
    )

    print("\n3. Resultados por distrito y semana:")
    print(resultado.to_string(index=False))

    print("\n4. Detalle de las edades anómalas:")

    detalle = anomalos[
        [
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
    ]

    print(detalle.to_string(index=False))

    archivo_resumen = REPORTES / "edades_anomalas_por_semana.csv"
    archivo_detalle = REPORTES / "detalle_edades_por_semana.csv"

    resultado.to_csv(
        archivo_resumen,
        index=False,
        encoding="utf-8-sig"
    )

    detalle.to_csv(
        archivo_detalle,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n5. Reportes generados:")
    print(archivo_resumen)
    print(archivo_detalle)

    print("\nNo se modificaron ni eliminaron registros.")


if __name__ == "__main__":
    main()

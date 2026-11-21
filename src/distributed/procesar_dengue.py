
import os
import sys
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, desc

# Usar el mismo Python del entorno virtual
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Rutas del proyecto
ROOT = Path(__file__).resolve().parents[2]
RUTA_CSV = ROOT / "data" / "raw"

spark = (
    SparkSession.builder
    .master("local[*]")
    .appName("EpidemiaDataAI-Procesamiento")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    archivos = list(RUTA_CSV.glob("*.csv"))

    if not archivos:
        print("No se encontró ningún CSV en data/raw/")
        print("Espera a que el integrante 2 coloque el dataset oficial.")
        sys.exit(0)

    archivo = archivos[0]
    print(f"Leyendo archivo: {archivo.name}")

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .option("encoding", "UTF-8")
        .csv(str(archivo))
    )

    print("\nDIMENSIONES:")
    print(f"Filas: {df.count()}")
    print(f"Columnas: {len(df.columns)}")

    print("\nCOLUMNAS:")
    df.printSchema()

    print("\nMUESTRA:")
    df.show(10, truncate=False)

    # Distribución en particiones
    df = df.repartition(4)

    print(f"\nPARTICIONES: {df.rdd.getNumPartitions()}")

    # Conteo de registros por departamento
    if "departamento" in df.columns:
        resumen = (
            df.groupBy("departamento")
            .agg(count("*").alias("total_registros"))
            .orderBy(desc("total_registros"))
        )

        print("\nREGISTROS POR DEPARTAMENTO:")
        resumen.show(30, truncate=False)
    else:
        print("\nNo se encontró la columna 'departamento'.")
        print("Revisar el nombre real de las columnas.")

finally:
    spark.stop()


import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import count


def test_agrupacion_por_departamento():
    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("TestEpidemiaDataAI")
        .config("spark.ui.enabled", "false")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.python.worker.reuse", "true")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    try:
        datos = [
            ("La Libertad", 35),
            ("La Libertad", 42),
            ("Piura", 28),
            ("Piura", 31),
        ]

        df = spark.createDataFrame(
            datos,
            ["departamento", "casos"]
        )

        resultado = (
            df.groupBy("departamento")
            .agg(count("*").alias("registros"))
        )

        valores = {
            fila["departamento"]: fila["registros"]
            for fila in resultado.collect()
        }

        assert valores == {
            "La Libertad": 2,
            "Piura": 2
        }

    finally:
        spark.stop()

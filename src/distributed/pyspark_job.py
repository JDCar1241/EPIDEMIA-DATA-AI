"""OPCIONAL: la misma agregación año x departamento con PySpark (si el curso exige Spark).
Con master=local[N] Spark usa varios hilos de UNA máquina (paralelismo, no distribución entre nodos).
Para un clúster real: --master spark://IP_MASTER:7077 (y workers iniciados en otras PCs).

    pip install pyspark      (requiere Java 17 o 21)
    python -m src.distributed.pyspark_job --master local[4]
"""
import argparse
import time

from .config import ESPERADO, resolver_csv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=None)
    ap.add_argument("--master", default="local[*]")
    a = ap.parse_args()
    from pyspark.sql import SparkSession, functions as F
    spark = SparkSession.builder.master(a.master).appName("EpidemiaDataAI").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    t0 = time.perf_counter()
    df = spark.read.csv(str(resolver_csv(a.csv)), header=True, inferSchema=False)
    res = (df.groupBy("ano", "departamento")
             .agg(F.count("*").alias("total_notificaciones"),
                  F.sum((F.col("tipo_dx") == "C").cast("int")).alias("casos_confirmados"),
                  F.sum((F.col("tipo_dx") == "P").cast("int")).alias("casos_probables"))
             .orderBy("ano", "departamento").collect())
    seg = time.perf_counter() - t0
    tot = sum(r.total_notificaciones for r in res)
    conf = sum(r.casos_confirmados for r in res)
    prob = sum(r.casos_probables for r in res)
    print(f"filas ano-departamento={len(res)} total={tot:,} confirmados={conf:,} probables={prob:,} "
          f"tiempo(lectura+proceso)={seg:.2f}s")
    ok = (len(res), tot, conf, prob) == (ESPERADO["filas_anio_departamento"], ESPERADO["total_notificaciones"],
                                         ESPERADO["casos_confirmados"], ESPERADO["casos_probables"])
    print("VALIDACIÓN:", "OK" if ok else "NO COINCIDE con los valores esperados")
    spark.stop()


if __name__ == "__main__":
    main()

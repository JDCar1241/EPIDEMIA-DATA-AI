
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum

spark = (
    SparkSession.builder
    .master("local[*]")
    .appName("EpidemiaDataAI")
    .getOrCreate()
)

# Datos simulados para comprobar el procesamiento
datos = [
    ("La Libertad", 2024, 10, 35),
    ("La Libertad", 2024, 11, 42),
    ("Lima", 2024, 10, 50),
    ("Piura", 2024, 10, 28),
    ("Piura", 2024, 11, 31),
    ("Lambayeque", 2024, 10, 19),
]

columnas = ["departamento", "anio", "semana", "casos"]

df = spark.createDataFrame(datos, columnas)

# Distribuir los datos en particiones
df = df.repartition(3, "departamento")

print("PARTICIONES:", df.rdd.getNumPartitions())

print("\nDATOS DE PRUEBA:")
df.show()

print("\nCASOS AGRUPADOS POR DEPARTAMENTO:")

resultado = (
    df.groupBy("departamento")
    .agg(spark_sum("casos").alias("total_casos"))
    .orderBy(col("total_casos").desc())
)

resultado.show()

spark.stop()

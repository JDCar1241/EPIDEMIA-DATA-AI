
from pathlib import Path
import pandas as pd

# Buscar el CSV original
DATA_DIR = Path("data/raw")
archivos = list(DATA_DIR.glob("*.csv"))

if not archivos:
    print("No se encontró ningún CSV en data/raw/")
    print("Descarga el dataset oficial y colócalo en esa carpeta.")
    raise SystemExit(1)

archivo = archivos[0]

print(f"\nArchivo: {archivo.name}")

# Leer una muestra para identificar estructura
df = pd.read_csv(archivo, low_memory=False)

print("\n========== DIMENSIONES ==========")
print(f"Filas: {df.shape[0]:,}")
print(f"Columnas: {df.shape[1]}")

print("\n========== COLUMNAS Y TIPOS ==========")
print(df.dtypes.to_string())

print("\n========== PRIMEROS 5 REGISTROS ==========")
print(df.head().to_string())

print("\n========== VALORES NULOS ==========")
print(df.isnull().sum().to_string())

print("\n========== DUPLICADOS ==========")
print(f"Filas duplicadas: {df.duplicated().sum():,}")

print("\n========== RESUMEN ESTADÍSTICO ==========")
print(df.describe(include="all").to_string())

print("\nInspección finalizada.")


import os
from pathlib import Path

# Directorio raíz del proyecto
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Directorios de datos
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"

# Directorios de módulos
MODELS_DIR = PROJECT_ROOT / "models"
DOCS_DIR = PROJECT_ROOT / "docs"

# Configuración de Spark
SPARK_APP_NAME = "EpidemiaDataAI"
SPARK_MASTER = os.getenv("SPARK_MASTER", "local[*]")
SPARK_PARTITIONS = int(os.getenv("SPARK_PARTITIONS", "4"))

# Configuración general
RANDOM_STATE = 42

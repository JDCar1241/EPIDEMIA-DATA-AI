# EPIDEMIA DATA AI – imagen de despliegue (API FastAPI + dashboard React).
#   docker build -t epidemia-data-ai .
#   docker run -p 8000:8000 epidemia-data-ai        ->  http://localhost:8000

# ---------- Etapa 1: compilar el dashboard ----------
FROM node:20-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---------- Etapa 2: API + archivos del proyecto ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    EPIDEMIA_MAX_WORKERS=8
# libgomp1: requerida por LightGBM; curl: descarga del dataset
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 curl \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements-deploy.txt .
RUN pip install -r requirements-deploy.txt

# Dataset oficial (112 MB) para el MapReduce en vivo: se descarga de la Plataforma Nacional de Datos
# Abiertos y se verifica su SHA-256. El MapReduce sobre este archivo produce los mismos resultados
# que sobre el dataset limpio (la limpieza geográfica no afecta a las columnas que usa).
ARG DESCARGAR_DATASET=1
ARG URL_DATASET=https://www.datosabiertos.gob.pe/sites/default/files/datos_abiertos_vigilancia_dengue_2000_2025_0.csv
ARG SHA_DATASET=7865e8b2f5a7aef1e8dce159444891f2c2e59b311d574f28c55aaca5a9abb8ba
RUN mkdir -p data/raw && if [ "$DESCARGAR_DATASET" = "1" ]; then \
      curl -fsSL --retry 3 -A "Mozilla/5.0" -o data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv "$URL_DATASET" \
      && (echo "$SHA_DATASET  data/raw/datos_abiertos_vigilancia_dengue_2000_2025_0.csv" | sha256sum -c - \
          || echo "AVISO: el dataset del portal cambió respecto a la versión validada del proyecto"); \
    fi

COPY src/ src/
COPY models/ models/
COPY data/reports/ data/reports/
COPY data/analysis/ data/analysis/
COPY results/ results/
COPY --from=frontend /app/frontend/dist frontend/dist

RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD curl -fs http://localhost:${PORT:-8000}/api/salud || exit 1
CMD ["sh", "-c", "uvicorn src.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

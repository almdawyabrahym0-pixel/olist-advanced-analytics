
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    "duckdb>=1.4.4" \
    "pandas==2.3.3" \
    "dbt-duckdb==1.12.0"

COPY ingestion/ ./ingestion/
COPY dbt/ ./dbt/

CMD ["python", "ingestion/load_to_duckdb.py"]

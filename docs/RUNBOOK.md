# Runbook: from nothing to the dashboard

Every command below is written to run from a fresh clone on Windows, macOS or Linux. Where a step
needs the full dataset, it says so.

## 1. Prerequisites

- Docker Desktop or Docker Engine with Compose v2.
- About 1 GB of free disk for the raw CSVs and the warehouse.
- Python 3.11 only if you want to run the notebooks or the app outside Docker.

## 2. Get the code

```bash
git clone https://github.com/almdawyabrahym0-pixel/olist-advanced-analytics.git
cd olist-advanced-analytics
```

## 3. Python environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

## 4. Install dependencies

```bash
pip install -r requirements-analytics.txt   # notebooks
pip install -r requirements-dashboard.txt   # Streamlit app
```

## 5. Get the data

Download the nine CSVs from the [dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and put them in `data/` under their original names, for example `olist_orders_dataset.csv` and `olist_order_items_dataset.csv`. The loader maps each filename to its table in `ingestion/load_to_duckdb.py`.

## 6. Run the pipeline

```bash
docker compose up --build olist-ingestion      # CSVs -> warehouse/olist.duckdb, schema raw
docker compose run --rm dbt dbt build --profiles-dir .   # staging, intermediate, marts and 70 tests
```

## 7. Load the model (SQL Server, optional)

None: the warehouse is DuckDB. `python inspect_warehouse.py` prints the tables and their row counts once the warehouse exists.

## 8. Rebuild the dashboard page

```bash
docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d --build dashboard
# the static page, index.html, ships with its aggregates embedded and needs no build step
```

## 9. Open it

- Streamlit app: http://localhost:8502
- Static page: open `index.html`, or the [published version](https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/).

## Troubleshooting

- **`dbt build` stops on a missing profile.** The repository has no `dbt/profiles.yml`. Create one with a `olist_analytics` target pointing at `/app/warehouse/olist.duckdb`, or mount your own.
- **`No files found in data/`.** The loader reads `/app/data` inside the container; check the volume in `docker-compose.yml`.
- **Notebooks need the warehouse.** Start Jupyter from `docker-compose.analytics.yml` so it sees the same volume.

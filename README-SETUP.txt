# Olist Dashboard Setup

## Files
- `streamlit_app/app.py`: six business pages plus a data explorer.
- `Dockerfile.dashboard`: isolated dashboard image.
- `requirements-dashboard.txt`: dashboard-only dependencies.
- `docker-compose.analytics.yml`: updated compose file containing both the existing Jupyter analytics service and the new dashboard service.

## Installation
1. Extract these files into the existing project root:
   `D:\DA.HEMA\Data\MY-Work\Olist`
2. When Windows asks whether to replace `docker-compose.analytics.yml`, choose **Replace**. The supplied version preserves the existing analytics service and adds `dashboard`.
3. From PowerShell in the project root, run:
   ```powershell
   docker compose -f docker-compose.yml -f docker-compose.analytics.yml config --services
   ```
   It should list `analytics`, `dbt`, `olist-ingestion`, and `dashboard` (the first three come from the existing base compose file).
4. Build and start only the dashboard:
   ```powershell
   docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d --build dashboard
   ```
5. Open:
   `http://localhost:8501`

The dashboard reads `warehouse/olist.duckdb` in read-only mode. It does not modify the warehouse.

# Olist Advanced Analytics Notebooks

Install from project root (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-analytics.txt
jupyter lab
```

Open notebooks under `notebooks/`. They locate `warehouse/olist.duckdb` relative to the project root and connect read-only. They use curated dbt models and marts; no raw CSV reload is performed.

Methodology notes:
- RFM uses delivered orders and recorded customer payments.
- Seller performance labels are provisional dbt classifications.
- Delivery prediction is a chronological retrospective baseline for delivered orders only and excludes post-outcome fields.
- Review score labels are not NLP sentiment. Portuguese lexicon output is exploratory and not validated.

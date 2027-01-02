<div align="center">
  <img src="assets/hero.svg" alt="Olist Advanced Analytics: 99,441 marketplace orders from September 2016 to August 2018, R$13.2 million of item value, 3,095 sellers, 8.11 percent of deliveries late" width="100%" />
</div>

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-warehouse-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![dbt](https://img.shields.io/badge/dbt-modelled-FF694B?style=for-the-badge&logo=dbt&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-portal-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-static_page-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-3DA639?style=for-the-badge)

![Orders](https://img.shields.io/badge/orders-99%2C441-e11d48?style=for-the-badge)
![Item value](https://img.shields.io/badge/item_value-R%2413.2M-e11d48?style=for-the-badge)
![Sellers](https://img.shields.io/badge/sellers-3%2C095-e11d48?style=for-the-badge)
![Late](https://img.shields.io/badge/delivered_late-8.11%25-e11d48?style=for-the-badge)

</div>

<p align="center">
  99,441 orders placed on a Brazilian marketplace between September 2016 and August 2018, by 96,096 customers,
  sold by 3,095 sellers. The raw CSVs land in DuckDB, dbt builds the warehouse in layers with tests on every key,
  five notebooks answer the business questions, and the results ship twice: a six-page Streamlit app and one static
  page that opens on any phone. Every number below is computed from the dataset.
</p>

<p align="center">
  <a href="https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/"><b>Live dashboard</b></a>
  &nbsp;·&nbsp;
  <a href="docs/DATA_SOURCE.md">Data source</a>
  &nbsp;·&nbsp;
  <a href="docs/DATA_QUALITY_CHECKS.md">Data quality checks</a>
  &nbsp;·&nbsp;
  <a href="docs/RUNBOOK.md">Runbook</a>
  &nbsp;·&nbsp;
  <a href="docs/ARCHITECTURE.svg">Architecture</a>
</p>

## Contents

| | |
|---|---|
| [The numbers at a glance](#the-numbers-at-a-glance) | The whole dataset in one table |
| [What the data says](#what-the-data-says) | Eight findings, each with a chart |
| [The dashboard](#the-dashboard) | Live page and the Streamlit portal |
| [How it works](#how-it-works) | Pipeline, model layers, files, quickstart |
| [Data quality](#data-quality) | What the tests catch |
| [What this does not claim](#what-this-does-not-claim) | Provenance and the limits of the numbers |

## The numbers at a glance

| Metric | Value |
|---|---|
| Orders | **99,441** |
| Delivered | 96,478 (**97.0%**) |
| Canceled | 625 (0.6%) |
| Order items | 112,650 |
| Item value | **R$13,221,498.11** |
| Freight charged | R$2,198,275.64 |
| Payments recorded | R$15,422,461.77 |
| Average order value | R$137.04 |
| Customers | 96,096 (93,358 with an RFM score) |
| Sellers | 3,095 |
| Sellers with at least one sale | 3,095, R$13,591,643.70 in seller sales |
| Delivered late | 7,827 of 96,476 (**8.11%**) |
| Reviews | 99,224, mean score **4.09** |
| Period | September 2016 to August 2018, with a truncated tail in September and October 2018 |

## What the data says

### 1. The marketplace multiplied by twenty-three, then the data stops

<img src="assets/monthly-revenue.png" alt="Monthly item value and order counts from October 2016 to October 2018, peaking at R$987,765 in November 2017" width="100%" />

October 2016 recorded 324 orders. November 2017 was the peak: 7,544 orders, 8,665 items and R$987,765.37 of item value. Through 2018 the marketplace held between 6,167 and 7,269 orders a month, and then the file simply ends: September 2018 has 16 orders and October 2018 has 4. That is a truncated export, not a collapse, and it is why the monthly chart stops where it does.

### 2. Health and beauty leads by value, not by volume

<img src="assets/categories.png" alt="Top categories by item value, led by health and beauty at R$1.26 million across 9,670 items" width="100%" />

`health_beauty` turns over R$1,258,681.34 on 9,670 items, ahead of `watches_gifts` at R$1,205,005.68 and `bed_bath_table` at R$1,036,988.68. `bed_bath_table` needs 11,115 items to reach its number, which is the whole story of the chart: some categories sell a lot of cheap things, others sell fewer expensive ones. The top fifteen categories carry R$10,368,422.15 across 87,757 items.

### 3. The buyers and the sellers sit in the same corner of the country

<img src="assets/states.png" alt="Orders by customer state, São Paulo first with 41,746 orders" width="100%" />

São Paulo state accounts for 41,746 orders (42.0%), then Rio de Janeiro with 12,852 and Minas Gerais with 11,635. The top fifteen states hold 95,571 of 99,441 orders. Seller geography is the same shape: 1,849 of 3,095 sellers (59.7%) are in São Paulo and take R$8.75m, 64.4% of seller sales. Distance is short for most of the marketplace, which makes the delivery numbers below harder to excuse.

### 4. Almost nobody comes back

<img src="assets/rfm.png" alt="RFM segments by revenue and average spend, champions highest at R$306 per customer" width="100%" />

93,099 of 96,096 customers (96.9%) bought once and never returned, spending R$155.98 each. The 2,948 repeat buyers spent R$292.57 and the 49 loyal ones R$780.35. Scored by recency, frequency and value, the 9,683 Champions are the most valuable group per head at R$306.25, while 11,198 At Risk customers spent R$166.53 each and have been quiet for 473 days on average. The largest segment by count, Loyal and Potential at 35,134, spends R$191.40 a head and was last seen 134 days ago.

### 5. A tenth of the sellers carry two thirds of the sales

<img src="assets/seller-segments.png" alt="Seller performance bands: 9.4 percent of sellers hold 66.27 percent of seller sales" width="100%" />

292 sellers (9.4%) are High Performers and hold R$9,007,790.26, which is 66.27% of seller sales. The 2,281 Low Performers are 73.7% of the seller base and hold 11.98%. The bands are thresholds written into the dbt model, so read this as a ranking of who matters operationally, not as an industry benchmark.

### 6. One delivery in twelve arrives late, and the worst month is March 2018

<img src="assets/late-delivery.png" alt="Share of delivered orders that arrived late, month by month, peaking at 21.36 percent in March 2018" width="100%" />

7,827 of the 96,476 delivered orders missed their estimated date, 8.11% overall. March 2018 was the worst month at 21.36% (1,496 late of 7,003), and November 2017, the peak sales month, hit 14.31%. The best month was June 2018 at 1.36%. Late delivery is not a steady background rate; it spikes exactly when volume spikes.

### 7. The estimate is padded, and the parcel still misses

<img src="assets/delivery-days.png" alt="Average estimated delivery days versus actual delivery days per month, estimate consistently higher" width="100%" />

In most months the checkout estimate promised 16 to 28 days and the parcel arrived in 8 to 17. The estimate is consistently more generous than reality, so the 8.11% late rate is not the product of an optimistic promise: those orders missed a deadline that already had slack built in.

### 8. Reviews are bimodal, and the late-delivery model does not work

<img src="assets/review-scores.png" alt="Distribution of 99,224 review scores, 57.8 percent five stars and 11.5 percent one star" width="100%" />

99,224 reviews average 4.09. 57,328 of them (57.8%) are five stars and 11,424 (11.5%) are one star, with very little in between. Most negative comments are written on a one-star review: 62.4% of the comments classified as negative sit on that score.

A classifier built to flag late deliveries before they ship, on 19,294 holdout orders with a 5.3% late rate, scored **ROC-AUC 0.4193 and PR-AUC 0.0467**, with 0.26 recall: 262 late orders caught against 5,471 false alarms. That is worse than a coin flip and it is reported here as a negative result. The features available at checkout, mostly distance and category, do not carry the signal. The delivery date slips later, in the carrier's hands, where this dataset cannot see it.

### Also worth knowing

- **Item value is not what the buyer paid.** Payments total R$15,422,461.77 against R$13,221,498.11 of item value and R$2,198,275.64 of freight. Revenue claims use payments; product claims use item value. Mixing them inflates every number.
- **A canceled order is not a sale.** 625 orders were canceled and are excluded from the delivery measures.
- **The review score is not a sentiment.** The score is a click; the comment is the text. They are analysed separately, in notebook 05.
- **Two customer classifications coexist.** The RFM segments above are computed in notebook 02 and never written back to the warehouse; `dim_customers.customer_segment` is a different classification from the dbt model. They are not interchangeable.

## The dashboard

The static page at **[almdawyabrahym0-pixel.github.io/olist-advanced-analytics](https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/)** carries the aggregates with a year filter for the monthly series, and opens on a phone.

<p align="center">
  <img src="Dashboard/Screens/web_overview.png" alt="Olist dashboard overview page with the monthly series, category split and state map" width="49%" />
  <img src="Dashboard/Screens/web_detail.png" alt="Olist dashboard detail page with RFM segments and seller performance" width="49%" />
</p>

The Streamlit portal in `streamlit_app/app.py` adds six business pages plus a data explorer over the warehouse. It reads `warehouse/olist.duckdb` read-only and never writes to it.

## How it works

<img src="docs/ARCHITECTURE.svg" alt="Olist analytics architecture: nine raw CSVs, DuckDB load, dbt warehouse, dbt tests, notebooks, Streamlit and static dashboard" width="100%" />

Nine public CSVs are loaded as-is into DuckDB, dbt builds the warehouse in layers and tests every key on the way, five notebooks answer the business questions, and the results ship twice. Raw data and the warehouse stay out of the repository, so the pipeline is the deliverable.

```
.
├── ingestion/load_to_duckdb.py        Checks nine files, loads each into raw.*
├── dbt/
│   ├── models/staging/                9 models: cast, rename, trim
│   ├── models/intermediate/           4 models: per-order aggregates
│   ├── models/marts/                  3 dimensions, 4 facts, 5 marts with schema tests
│   └── tests/                         7 singular tests: keys, relationships, uniqueness
├── notebooks/                         01 EDA, 02 RFM, 03 sellers, 04 delivery, 05 reviews
├── streamlit_app/app.py               Six business pages plus a data explorer
├── index.html                         Static Plotly dashboard for GitHub Pages
├── docs/                              Architecture, data source, quality checks, runbook
├── Dockerfile                         Ingestion image: DuckDB and dbt
├── Dockerfile.analytics               Jupyter analytics image
├── Dockerfile.dashboard               Streamlit dashboard image
└── docker-compose.yml                 Ingestion, dbt and analytics services
```

| Layer | What it holds | What it proves |
|---|---|---|
| `raw` | The nine CSVs, loaded with `read_csv_auto` | Nothing. It is the source, untouched |
| `staging` | Cast and renamed columns, one model per file | Types are right before anything joins |
| `intermediate` | Order-level aggregates of items, payments, reviews | One row per order, joins already reconciled |
| `marts` | 3 dimensions, 4 facts, 5 business tables | The numbers the notebooks and the app read |
| `tests` | 7 singular + 63 schema definitions | A broken key fails the build instead of a chart |

### Quickstart

Prerequisites: Docker, or Python 3.11+ with DuckDB and dbt-duckdb installed locally.

```bash
git clone https://github.com/almdawyabrahym0-pixel/olist-advanced-analytics.git
cd olist-advanced-analytics

# 1. Put the nine Olist CSVs in data/ (see docs/DATA_SOURCE.md for the file list)
python ingestion/load_to_duckdb.py          # builds warehouse/olist.duckdb

# 2. Build the models and run every test
cp dbt/profiles.yml.example dbt/profiles.yml
cd dbt && dbt build --profiles-dir . && cd ..

# 3. Explore
jupyter lab notebooks/                       # the five notebooks
python -m streamlit run streamlit_app/app.py # the portal, on :8501
```

With Docker instead: `docker compose run --rm olist-ingestion`, then `docker compose run --rm dbt dbt build --profiles-dir .`, then `docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d --build dashboard` for the portal on `:8502`. The full sequence, including the Windows notes, is in [`docs/RUNBOOK.md`](docs/RUNBOOK.md).

### Stack

| Piece | Version | Role |
|---|---|---|
| Python | 3.11+ | Ingestion, notebooks, app |
| DuckDB | 1.4.4+ | Warehouse file, read by dbt and Streamlit |
| dbt-duckdb | 1.x | Staging, intermediate and mart models, all tests |
| pandas / numpy | 2.3.3 / 2.0+ | Notebook analysis |
| scikit-learn | 1.5+ | The late-delivery classifier |
| Plotly / Streamlit | 6.0+ / 1.40+ | Static page and portal |
| matplotlib | 3.9+ | The charts in this README |

## Data quality

The tests run on every `dbt build`, so a broken join fails the pipeline rather than quietly changing a number.

- **Singular key tests**, 7 SQL files in `dbt/tests/`: composite-key uniqueness on order items and payments, and every item, payment and review pointing at an existing order.
- **Schema tests**, 63 definitions across 10 YAML files: not null, unique, relationships and accepted values on staging, intermediate and mart models.
- **Referential coverage**: items to products and sellers, payments to orders, reviews to orders.
- **What the ingestion checks**: all nine files exist before anything is written.

The full list, with the columns each test covers, is in [`docs/DATA_QUALITY_CHECKS.md`](docs/DATA_QUALITY_CHECKS.md).

## What this does not claim

- **The raw CSVs are not in this repository.** They are the public Olist dataset (CC BY-NC-SA 4.0). The pipeline, the models and the notebooks are the deliverable. Figures in this README are computed from the dataset and match the aggregates the dashboard is built on.
- **The period is September 2016 to August 2018 in substance.** September and October 2018 contain 16 and 4 orders, a truncated export, and are excluded from every rate.
- **Item value is not revenue.** No profit, margin, commission or take rate is claimed anywhere: the dataset has no cost side.
- **The seller bands are thresholds, not benchmarks.** High, Medium and Low are set in the dbt model to rank sellers against each other.
- **The late-delivery model is a negative result.** ROC-AUC 0.4193 is reported because it was measured, not because it works. No deployment claim is made.
- **The review sentiment is a keyword classifier, not a judgement of the writing.** It is used to split comments, not to grade customers.
- **Geolocation is zip-prefix level.** State maps are accurate at state level and should not be read as city maps.

## Documentation

| File | What it holds |
|---|---|
| [`docs/DATA_SOURCE.md`](docs/DATA_SOURCE.md) | The nine files, their grain, the licence and what is not in the repo |
| [`docs/DATA_QUALITY_CHECKS.md`](docs/DATA_QUALITY_CHECKS.md) | Every test and the column it guards |
| [`docs/RUNBOOK.md`](docs/RUNBOOK.md) | Build, run and rebuild, including the Docker path |
| [`docs/ARCHITECTURE.svg`](docs/ARCHITECTURE.svg) | The pipeline, end to end |
| [`README_NOTEBOOKS.md`](README_NOTEBOOKS.md) | What each of the five notebooks answers |

## Credits

Built by **Ibrahim Al-Maadawi** (D.A. HEMA). Data: the Olist Brazilian e-commerce public dataset, published by Olist on Kaggle under CC BY-NC-SA 4.0. Code under the MIT licence in [`LICENSE`](LICENSE).

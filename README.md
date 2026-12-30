# Olist Advanced Analytics

An end-to-end analysis of the Olist Brazilian marketplace: 99,441 orders placed between September 2016 and October 2018 by 96,096 customers, sold by 3,095 sellers. The raw CSVs land in DuckDB, dbt builds the warehouse in layers with tests on every key, five notebooks answer the business questions, and the results ship twice: a six-page Streamlit app for exploring the warehouse, and one static Plotly page on GitHub Pages that opens on any phone.

Built by Ibrahim Al-Maadawi (D.A. HEMA).

**Live dashboard:** [almdawyabrahym0-pixel.github.io/olist-advanced-analytics](https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/) — one static page over the notebook aggregates, with a year filter for the monthly series.

## The business problem

A marketplace has three customers at once: the buyer who wants the parcel on time, the seller who wants the sales, and the operator who carries the cost of both failing. Olist's public dataset lets one analysis serve all three, but only if the measures stay honest. Item value is not what the buyer paid, a canceled order is not a sale, and a review score is not a sentiment. The project answers:

1. How big is the marketplace, and how did it grow month by month?
2. What sells, and where are the buyers and the sellers?
3. Which customers are worth keeping, and which have already gone quiet?
4. Which sellers carry the revenue, and how concentrated is that?
5. Where does delivery fail, and can a checkout-time model see it coming?
6. What do buyers actually write in the reviews?

## Data source, date and licence

| | |
|---|---|
| Dataset | Olist Brazilian e-commerce public dataset (9 CSV files) |
| Publisher | Olist, published on Kaggle |
| Link | https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce |
| Licence | CC BY-NC-SA 4.0, as listed on the dataset page (checked 30 December 2026) |
| Period | Orders placed between September 2016 and October 2018 |
| Size | 99,441 orders, 96,096 customers, 3,095 sellers, 9 files |
| Grain | One row per order, order item, payment, review, customer, seller, product, geolocation zip prefix |
| Provenance status | Recorded: the README names the dataset and its size |

The nine files and what each row means are listed in the README's *The data* section, together with the two rules the model applies: item value is not what the buyer paid, and a cancelled order is not a sale.

The full record, including what is and is not in the repository, is in [`docs/DATA_SOURCE.md`](docs/DATA_SOURCE.md).

Nine CSVs from the public Olist dataset, loaded as-is into `raw.*`:

| File | Grain | Used for |
| --- | --- | --- |
| `olist_orders_dataset.csv` | one row per order | status, purchase, approval, carrier and delivery timestamps, estimated delivery |
| `olist_order_items_dataset.csv` | one row per item in an order | price, freight, product, seller |
| `olist_order_payments_dataset.csv` | one row per payment | payment type, installments, value |
| `olist_order_reviews_dataset.csv` | one row per review | score, comment title and message |
| `olist_customers_dataset.csv` | one row per customer_id | city, state, `customer_unique_id` |
| `olist_sellers_dataset.csv` | one row per seller | city, state |
| `olist_products_dataset.csv` | one row per product | category, weight, photo and description lengths |
| `olist_geolocation_dataset.csv` | zip prefix coordinates | loaded and staged, not used in the marts |
| `product_category_name_translation.csv` | Portuguese to English category | readable category names |

The grain matters. `customer_id` is per order, `customer_unique_id` is per person, and every customer metric in the marts uses `customer_unique_id`; using the wrong one inflates the customer count by roughly the number of repeat orders.

## Structure and how to run

<p align="center">
  <img src="docs/ARCHITECTURE.svg" alt="Olist analytics architecture: nine raw CSVs, DuckDB load, dbt warehouse, dbt tests, notebooks, Streamlit and static dashboard" width="100%" />
</p>

Nine public CSVs are loaded as-is into DuckDB, dbt builds the warehouse in layers and tests every key on the way, five notebooks answer the business questions, and the results ship twice: a six-page Streamlit app for exploring the warehouse and one static page for a phone. Raw data and the warehouse stay out of the repository, so the pipeline is the deliverable.
```
.
├── index.html                       The live dashboard: one static page, aggregates embedded
├── ingestion/
│   └── load_to_duckdb.py            Loads the nine raw CSVs into DuckDB schema raw
├── dbt/
│   ├── models/staging/              9 models: cast, rename, translate categories
│   ├── models/intermediate/         4 models: per-order aggregates and enrichment
│   ├── models/marts/                3 dimensions, 4 facts, 5 marts with schema tests
│   └── tests/                       7 singular tests: keys, relationships, uniqueness
├── notebooks/
│   ├── 01_Exploratory_Data_Analysis.ipynb
│   ├── 02_Customer_RFM_Analysis.ipynb
│   ├── 03_Seller_Performance_Analysis.ipynb
│   ├── 04_Delivery_Analysis_and_Prediction.ipynb
│   └── 05_Review_and_Sentiment_Analysis.ipynb
├── streamlit_app/app.py             Six business pages plus a data explorer
├── inspect_warehouse.py             Prints the tables and row counts in the warehouse
├── Dockerfile                       Ingestion image: DuckDB and dbt
├── Dockerfile.analytics             Jupyter image for the notebooks
├── Dockerfile.dashboard             Streamlit image
├── docker-compose.yml               Ingestion and dbt services
├── docker-compose.analytics.yml     Jupyter and dashboard services
└── requirements-analytics.txt / requirements-dashboard.txt
```

The raw CSVs and the built warehouse are not in the repository: `data/` and `warehouse/*.duckdb` are in `.gitignore`, because the files are hundreds of megabytes and the warehouse is reproducible from them. Everything else needed to rebuild it is here.
| Layer | Models | What they do |
| --- | --- | --- |
| staging | 9 | Cast timestamps and money, rename columns, join the English category names |
| intermediate | 4 | Aggregate items, payments and reviews per order, then enrich the order with all three |
| marts | 12 | `dim_customers`, `dim_products`, `dim_sellers`, `fct_orders`, `fct_order_items`, `fct_payments`, `fct_reviews`, and the five `mart_*` tables the notebooks read |
| tests | 7 singular + schema tests | Composite-key uniqueness on items and payments, and every child-to-parent relationship |

`fct_orders` is the single order-level fact the rest of the project trusts: one row per order with item counts, item value, freight, payment total, review score and delivery days attached. `mart_sales_performance`, `mart_customer_analytics`, `mart_seller_performance`, `mart_delivery_analytics` and `mart_review_analytics` are the business-facing aggregates, and each one is defined once so the notebooks and the Streamlit app cannot drift apart.
```
nine CSVs  ->  raw.* in DuckDB  ->  staging  ->  intermediate  ->  marts  ->  notebooks, Streamlit, static dashboard
```

The ingestion script checks that all nine files exist before it writes anything, loads each one into `raw.*` with `read_csv_auto`, and creates the warehouse file if needed. dbt then builds the layers in order: staging casts and renames, intermediate aggregates per order, marts publish the dimensions, facts and business tables, and the seven singular tests run against the keys and relationships so a broken join fails the build instead of quietly changing a number.

```bash
docker compose up --build olist-ingestion
docker compose run --rm dbt dbt build --profiles-dir .
docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d --build dashboard
```

The full walkthrough, including the data step and any SQL load, is in [`docs/RUNBOOK.md`](docs/RUNBOOK.md).

## Data quality tests

Run of record: no row-level run is possible inside the repository: the CSVs are not stored here. What follows is the test suite that runs at build time plus the figures the project records from its own runs.

- **dbt schema tests** - not null, unique, relationships and accepted values on staging, intermediate and mart models: 63 test definitions across 10 YAML files
- **Singular key tests** - order_items and payments composite keys unique; every item, payment and review points at an existing order: 7 SQL tests in dbt/tests/
- **Referential coverage** - order items to products and sellers, payments to orders, reviews to orders: covered by the singular relationship tests
- **Delivery model** - trained without post-outcome fields (delivery date, review, payments): ROC-AUC 0.4193, reported as failed
- **Measure separation** - item value, customer payments and item value on all orders kept apart: R$13.22m, R$15.42m, R$13.59m labelled separately
- **Edge months** - months with a handful of orders are visible rather than trimmed: Sep 2016: 4 orders; Sep/Oct 2018: 16 and 4

Every check, with the method and what it does not cover, is in [`docs/DATA_QUALITY_CHECKS.md`](docs/DATA_QUALITY_CHECKS.md).

## Results and limits

Every figure below is computed in the notebooks from the marts in this repository. The full breakdown, with charts, is on the live dashboard.

**Scale.** 99,441 orders, 112,650 items, R$13,591,643.70 of item value and R$2,251,909.54 of freight across the whole window. 96,478 orders were delivered (97.0%), 625 canceled (0.6%), the rest are in intermediate statuses. On delivered orders only, product revenue is R$13,221,498.11 and buyers paid R$15,422,461.77 in total, which is the same money plus freight. Average order value is R$137.04.

**Growth, and where it stops.** Monthly order count climbs from 324 in October 2016 to a peak of 7,544 in November 2017, then settles in the 6,000 to 7,300 range through 2018. November 2017 is also the revenue peak at R$987,765.37 of product revenue on 8,665 items. September and October 2018 carry 16 and 4 orders: the collection window ends there, so those months are a truncated tail, not a collapse.

**What sells.** Health and beauty leads with R$1,258,681.34 on 9,670 items, then watches and gifts at R$1,205,005.68 and bed, bath and table at R$1,036,988.68. Those fifteen categories carry R$10.37m of item value between them, most of it on delivered orders.

**Where the buyers are.** São Paulo state places 41,746 orders, 42.0% of the marketplace, ahead of Rio de Janeiro (12,852) and Minas Gerais (11,635). The fifteen largest states account for 95,571 orders, so the long tail is small.

**Who is worth keeping.** Of 93,358 customers with at least one delivered order, the RFM segmentation puts 9,683 in Champions (R$2,965,384.94 of payments, R$306.25 each on average) and 35,134 in Loyal or Potential Loyal, the largest single group. 11,198 sit in At Risk with R$1,864,797.76 at an average of 473 days since their last purchase, which is where retention spend has the most to recover. The harder number is repeat behaviour: 93,099 customers bought once and never returned, 96.9% of the base, and the 2,948 who came back spend R$292.57 on average against R$155.98 for a one-time buyer.

**Who carries the sales.** 292 of the 3,095 sellers (9.4%) are High Performers and hold 66.27% of seller sales; the 2,281 Low Performers hold 11.98%. Geography compounds it: 1,849 sellers (59.7%) sit in São Paulo state and account for R$8.75m, 64.4% of seller sales. The performance bands are thresholds set in the dbt model, not an industry benchmark, so read them as a ranking rather than a verdict.

**Where delivery fails.** 7,827 of 96,476 delivered orders arrived after the estimated date, 8.11% overall, and the rate is not stable: 1.36% in June 2018 against 21.36% in March 2018 (1,496 orders late out of 7,003) and 14.31% in November 2017. Actual delivery time is 8 to 17 days in most months while the estimate given at checkout runs 16 to 28 days, so the promise is padded and still missed in the bad months.

**What the model is worth.** The late-delivery classifier is a negative result and the repository says so. On a chronological holdout of 19,294 orders with a 5.3% late rate, it scores ROC-AUC 0.4193 and PR-AUC 0.0467: below random on ranking, and barely above the base rate on precision. Recall on late orders is 0.26 with 5,471 false alarms against 262 hits. The conclusion is not "tune the model", it is that checkout-time attributes in this dataset do not carry the signal: the late deliveries cluster in a few calendar months, which is an operational cause, not an order-level one.

**What the reviews say.** 99,224 reviews carry a score: 57,328 five-star (57.8%) and 11,424 one-star (11.5%), an average of 4.09. 40,950 reviews carry comment text (41.27%). The most frequent words are `produto` (19,614), `prazo` (8,598) and `entrega` (7,000): product, deadline, delivery. The score-based labels and the text-based lexicon are kept apart on purpose, because the lexicon is a 30-word seed list and is not a sentiment model.

**Limits.** - **The raw data and the warehouse are not in the repository.** Every number here is reproducible from the CSVs, not verifiable inside the repo without them.
- **Measures are not interchangeable.** Product revenue counts item value on delivered orders (R$13.22m); customer payments count what buyers paid including freight (R$15.42m); item value across all 99,441 orders, delivered or not, is R$13.59m. The notebooks, the app and the dashboard label which one they show.
- **The model failed and is reported as failed.** ROC-AUC 0.4193 is worse than random. It is kept in the repository as a documented negative result, not as a product.
- **The delivery model excludes post-outcome fields by design** (actual delivery date, review, payment aggregates), which is the honest constraint but also the reason it cannot see what a later analysis would.
- **The sentiment layer is exploratory.** A 30-word Portuguese seed lexicon with no negation or irony handling, evaluated against review scores rather than human labels. Treat the agreement with the scores as a sanity check.
- **Two customer classifications coexist.** The RFM segments in notebook 02 are computed in the notebook and never written back to the warehouse; `dim_customers.customer_segment` is a different classification from the dbt model. Do not mix them.
- **Edge months are thin.** September 2016 has 4 orders and September to October 2018 have 16 and 4; the monthly charts include them and label the truncation.
- **Geolocation is loaded but unused.** The zip-prefix coordinates are staged and not joined into any mart, so there is no distance analysis here.

## Dashboard

<p align="center">
  <a href="https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/"><img src="Dashboard/Screens/web_overview.png" alt="Olist dashboard, live page: orders and delivered orders by month, product revenue, average order value" width="100%" /></a>
</p>
<p align="center">
  <img src="Dashboard/Screens/web_detail.png" alt="Olist dashboard, live page: late delivery rate, review scores, top categories, customer states" width="100%" />
</p>
<p align="center"><sub>Screenshots captured from the live page on 30 December 2026, 2400 px wide.</sub></p>

## Reproducing the results

Prerequisites: Docker, or Python 3.11+ with DuckDB and dbt-duckdb installed locally.

1. Download the nine CSVs from the public Olist dataset and put them in `data/` at the repository root.
2. Load the warehouse:

```
docker compose up olist-ingestion
```

3. Build the models. dbt needs a `dbt/profiles.yml` (git-ignored) pointing at the DuckDB file. Copy the
   ready-made example first: `cp dbt/profiles.yml.example dbt/profiles.yml`.

```yaml
olist_analytics:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: /app/warehouse/olist.duckdb
      schema: main
```

```
docker compose run --rm dbt dbt build --profiles-dir .
```

4. Notebooks and the Streamlit app:

```
docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d analytics dashboard
```

Jupyter is on `http://localhost:8888` and the dashboard on `http://localhost:8502`. The dashboard reads `warehouse/olist.duckdb` read-only and never writes to it.

Without Docker, run `python ingestion/load_to_duckdb.py` (edit the two paths at the top), then `dbt build` from the `dbt/` folder, then `python -m streamlit run streamlit_app/app.py` with `duckdb`, `pandas`, `plotly` and `streamlit` installed from `requirements-dashboard.txt`.

The static dashboard needs none of that: `index.html` is self-contained apart from the Plotly CDN script.
```bash
docker compose up --build olist-ingestion
docker compose run --rm dbt dbt build --profiles-dir .
docker compose -f docker-compose.yml -f docker-compose.analytics.yml up -d --build dashboard
```

The full walkthrough, including the data step and the SQL Server load, is in
[`docs/RUNBOOK.md`](docs/RUNBOOK.md).

## Documentation

- [`docs/DATA_SOURCE.md`](docs/DATA_SOURCE.md) - where the data comes from, its period, size and licence.
- [`docs/DATA_QUALITY_CHECKS.md`](docs/DATA_QUALITY_CHECKS.md) - every check run against the files, with its result.
- [`docs/RUNBOOK.md`](docs/RUNBOOK.md) - setup, data, pipeline, SQL load and dashboard rebuild.

- [`docs/DATA_SOURCE.md`](docs/DATA_SOURCE.md) - where the data comes from, its period, size and licence.
- [`docs/DATA_QUALITY_CHECKS.md`](docs/DATA_QUALITY_CHECKS.md) - every check run against the files, with its result.
- [`docs/RUNBOOK.md`](docs/RUNBOOK.md) - setup, data, pipeline, SQL load and dashboard rebuild.
- [`docs/ARCHITECTURE.svg`](docs/ARCHITECTURE.svg) - the pipeline diagram used above.

## Credits

Source data: the public Olist Brazilian e-commerce dataset. Warehouse, models, notebooks, Streamlit app, dashboard and this README by Ibrahim Al-Maadawi, signed D.A. HEMA.

<p align="center">
  <a href="https://almdawyabrahym0-pixel.github.io/olist-advanced-analytics/"><img src="https://img.shields.io/badge/Live_dashboard-e11d48?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live dashboard" /></a>
  <a href="https://almdawyabrahym0-pixel.github.io/Portfolio/"><img src="https://img.shields.io/badge/Portfolio-121828?style=for-the-badge&logo=googlechrome&logoColor=e11d48" alt="Portfolio" /></a>
  <a href="https://github.com/almdawyabrahym0-pixel/olist-advanced-analytics"><img src="https://img.shields.io/badge/Repository-121828?style=for-the-badge&logo=github&logoColor=white" alt="Repository" /></a>
</p>

Run `python scripts/check_repo.py` to re-check the data and the documentation contract; the same script is
ready as a GitHub Actions job in `scripts/ci/checks.yml`.

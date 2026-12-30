# Data quality checks

**Run of record:** no row-level run is possible inside the repository: the CSVs are not stored here. What follows is the test suite that runs at build time plus the figures the project records from its own runs.

**Method:** dbt schema tests and singular tests, read from `dbt/models/**/*.yml` and `dbt/tests/`; headline figures read from the README and the notebooks.

| # | Check | What it tests | Result |
|---:|---|---|---|
| 1 | dbt schema tests | not null, unique, relationships and accepted values on staging, intermediate and mart models | 63 test definitions across 10 YAML files |
| 2 | Singular key tests | order_items and payments composite keys unique; every item, payment and review points at an existing order | 7 SQL tests in dbt/tests/ |
| 3 | Referential coverage | order items to products and sellers, payments to orders, reviews to orders | covered by the singular relationship tests |
| 4 | Delivery model | trained without post-outcome fields (delivery date, review, payments) | ROC-AUC 0.4193, reported as failed |
| 5 | Measure separation | item value, customer payments and item value on all orders kept apart | R$13.22m, R$15.42m, R$13.59m labelled separately |
| 6 | Edge months | months with a handful of orders are visible rather than trimmed | Sep 2016: 4 orders; Sep/Oct 2018: 16 and 4 |

## What these checks mean

The checks live where the data is built, so they run on every `dbt build` and a failure stops the build. The two measure families are kept apart on purpose: product revenue counts item value on delivered orders, customer payments count what buyers paid including freight, and neither is presented as the other.

## What is not checked

- No row-level check can be re-run from a clone without the CSVs.
- The sentiment layer is exploratory and has no labelled evaluation set.
- The RFM segments in notebook 02 are computed in the notebook and never written back to the warehouse, so they are not covered by the dbt tests.

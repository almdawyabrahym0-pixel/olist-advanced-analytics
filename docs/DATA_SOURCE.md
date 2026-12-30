# Data source

Everything the dashboard reports starts here. This page records where the data came from, what
period it covers, how much of it there is, and what the licence allows.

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

## What is in this repository

The ingestion script, the dbt project with its models and tests, the five notebooks, the Streamlit app, the Docker files and the static dashboard page.

## What is not in this repository

The nine raw CSVs and the built DuckDB warehouse. Both are in `.gitignore` because they run to hundreds of megabytes; the warehouse is rebuilt from the CSVs by the pipeline.

## Known limits of the source

- The dataset is a marketplace snapshot from 2016-2018. Nothing in it describes Olist today.
- September 2016 holds 4 orders and September to October 2018 hold 16 and 4; the monthly charts include them and label the truncation.
- Geolocation is loaded but never joined into a mart, so there is no distance analysis here.
- Reviews are Portuguese text scored against a 30-word seed lexicon, not against human labels.

*Source page checked 30 December 2026. If a line above says the source is not recorded, that is the honest
state of the repository: it is not a gap to fill with a guess.*

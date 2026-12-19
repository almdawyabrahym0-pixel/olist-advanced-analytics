
from pathlib import Path
import duckdb

# Project paths inside Docker
DATA_DIR = Path("/app/data")
WAREHOUSE_DIR = Path("/app/warehouse")
DB_PATH = WAREHOUSE_DIR / "olist.duckdb"

# CSV files and their target table names
FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
}


def main():
    print("=" * 60)
    print("OLIST DATA INGESTION PIPELINE")
    print("=" * 60)

    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

    # Check all source files before loading
    missing_files = [
        filename
        for filename in FILES.values()
        if not (DATA_DIR / filename).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Missing CSV files:\n" + "\n".join(missing_files)
        )

    con = duckdb.connect(str(DB_PATH))

    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")

        total_rows = 0

        for table_name, filename in FILES.items():
            csv_path = (DATA_DIR / filename).as_posix()

            print(f"\nLoading: {filename}")

            con.execute(
                f"""
                CREATE OR REPLACE TABLE raw.{table_name} AS
                SELECT *
                FROM read_csv_auto(
                    '{csv_path}',
                    header = true,
                    sample_size = -1
                )
                """
            )

            row_count = con.execute(
                f"SELECT COUNT(*) FROM raw.{table_name}"
            ).fetchone()[0]

            columns = con.execute(
                f"DESCRIBE raw.{table_name}"
            ).fetchall()

            total_rows += row_count

            print(f"Table: raw.{table_name}")
            print(f"Rows: {row_count:,}")
            print(f"Columns: {len(columns)}")

        print("\n" + "=" * 60)
        print("INGESTION COMPLETED SUCCESSFULLY")
        print(f"Tables loaded: {len(FILES)}")
        print(f"Total rows: {total_rows:,}")
        print(f"Database: {DB_PATH}")
        print("=" * 60)

    finally:
        con.close()


if __name__ == "__main__":
    main()

"""Load the 9 Olist CSV files from data/raw/ into data/olist.duckdb (one table each).

Idempotent: every run replaces the tables. Usage: python analysis/build_db.py
"""

import logging
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "olist.duckdb"

TABLES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


def main() -> int:
    missing = [f for f in TABLES.values() if not (RAW_DIR / f).exists()]
    if missing:
        logger.error("Missing files in %s: %s. Run scripts/download_data.py first.", RAW_DIR, ", ".join(missing))
        return 1
    with duckdb.connect(str(DB_PATH)) as con:
        for table, file in TABLES.items():
            con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv_auto(?, header = true)",
                        [str(RAW_DIR / file)])
            rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            logger.info("%-22s %9d rows", table, rows)
    logger.info("Database ready: %s", DB_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())

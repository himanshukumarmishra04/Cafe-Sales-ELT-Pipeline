"""EL step (local): load the raw CSV into DuckDB as raw.cafe_sales, exactly as-is.

Every column is loaded as text. Cleaning happens later, in dbt (the "T" in ELT).
Run from the project root:  python scripts/load_raw.py
"""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "raw" / "dirty_cafe_sales.csv"
DB = ROOT / "coffee_shop.duckdb"

COLS = {
    "Transaction ID": "transaction_id", "Item": "item", "Quantity": "quantity",
    "Price Per Unit": "price_per_unit", "Total Spent": "total_spent",
    "Payment Method": "payment_method", "Location": "location",
    "Transaction Date": "transaction_date",
}

if not CSV.exists():
    raise SystemExit(f"{CSV} not found. Run: python scripts/generate_raw_data.py")

# dtype=str + only truly empty cells become NULL (ERROR / UNKNOWN stay as text)
df = pd.read_csv(CSV, dtype=str, keep_default_na=False, na_values=[""]).rename(columns=COLS)
missing = set(COLS.values()) - set(df.columns)
if missing:
    raise SystemExit(f"CSV is missing expected columns: {sorted(missing)}")

con = duckdb.connect(str(DB))
con.execute("create schema if not exists raw")
con.register("raw_df", df[list(COLS.values())])
con.execute("create or replace table raw.cafe_sales as select *, current_timestamp as _loaded_at from raw_df")
n = con.execute("select count(*) from raw.cafe_sales").fetchone()[0]
con.close()
print(f"Loaded {n:,} rows into raw.cafe_sales in {DB.name}")

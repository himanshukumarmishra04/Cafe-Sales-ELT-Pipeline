"""Export the mart tables from DuckDB to CSV (for Power BI import or backup).
Run after `dbt build`:  python scripts/export_marts.py
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "exports"
OUT.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(ROOT / "coffee_shop.duckdb"), read_only=True)
for table in ["fct_sales", "dim_product", "dim_location", "dim_payment_method", "dim_date", "dq_summary"]:
    path = OUT / f"{table}.csv"
    con.execute(f"copy marts.{table} to '{path.as_posix()}' (header, delimiter ',')")
    n = con.execute(f"select count(*) from marts.{table}").fetchone()[0]
    print(f"{table:20s} {n:>7,} rows -> {path.relative_to(ROOT)}")
con.close()

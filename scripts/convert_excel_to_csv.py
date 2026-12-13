"""Convert the POS Excel export to a CSV that Snowflake can COPY INTO.

Dates/times are written as plain strings on purpose: the RAW layer keeps
everything as text, and the dbt staging layer is responsible for typing it.
"""
import pandas as pd

df = pd.read_excel("Coffee_Shop_Sales.xlsx")
df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce").dt.strftime("%Y-%m-%d")
df["transaction_time"] = df["transaction_time"].astype(str)
df.to_csv("data/Coffee_Shop_Sales.csv", index=False)
print(f"Wrote {len(df):,} rows to data/Coffee_Shop_Sales.csv")

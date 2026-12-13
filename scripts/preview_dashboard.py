"""Quick matplotlib preview of the marts (reads data/exports/*.csv).
Not a Power BI replacement - a sanity check / screenshot fallback.
Run:  python scripts/preview_dashboard.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "data" / "exports"
fct = pd.read_csv(E / "fct_sales.csv", parse_dates=["date_day"])
prod = pd.read_csv(E / "dim_product.csv")
loc = pd.read_csv(E / "dim_location.csv")
pay = pd.read_csv(E / "dim_payment_method.csv")
dt = pd.read_csv(E / "dim_date.csv", parse_dates=["date_day"])
dq = pd.read_csv(E / "dq_summary.csv").sort_values("sort_order")

df = (fct.merge(prod, on="product_key").merge(loc, on="location_key")
         .merge(pay, on="payment_method_key").merge(dt, on="date_day"))

fig, ax = plt.subplots(2, 3, figsize=(17, 9))
fig.suptitle(f"Cafe Sales (preview)   Revenue \\${df.revenue.sum():,.0f}   "
             f"Transactions {len(df):,}   Avg ticket \\${df.revenue.mean():.2f}", fontsize=14)

m = df.groupby("month_start").revenue.sum()
ax[0, 0].plot(m.index, m.values, marker="o"); ax[0, 0].set_title("Monthly revenue")
ax[0, 0].tick_params(axis="x", rotation=45)

p = df.groupby("item_name").revenue.sum().sort_values()
ax[0, 1].barh(p.index, p.values); ax[0, 1].set_title("Revenue by product")

l = df.groupby("location_name").revenue.sum()
ax[0, 2].pie(l.values, labels=l.index, autopct="%1.0f%%"); ax[0, 2].set_title("Revenue by channel")

w = df.groupby(["day_of_week_number", "day_name"]).revenue.sum().reset_index().sort_values("day_of_week_number")
ax[1, 0].bar(w.day_name.str[:3], w.revenue); ax[1, 0].set_title("Revenue by weekday")

c = df.groupby("payment_method_name").revenue.sum().sort_values()
ax[1, 1].barh(c.index, c.values); ax[1, 1].set_title("Revenue by payment method")

ax[1, 2].barh(dq.metric[::-1], dq.row_count[::-1]); ax[1, 2].set_title("Data-quality funnel (rows)")
ax[1, 2].tick_params(axis="y", labelsize=8)

plt.tight_layout()
out = ROOT / "docs" / "dashboard_preview.png"
fig.savefig(out, dpi=110)
print("Saved", out)

"""Generate a messy cafe POS export (data/raw/dirty_cafe_sales.csv).

Mimics a real dirty POS file: ERROR / UNKNOWN / blank values, mixed date formats,
stray whitespace and duplicated rows. Seeded, so every run gives the same file.

If you already have a real file with the same 8 columns (e.g. the public Kaggle
"Cafe Sales - Dirty Data" file), just save it as data/raw/dirty_cafe_sales.csv and skip this script.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "dirty_cafe_sales.csv"

MENU = {  # item -> menu price
    "Coffee": 2.0, "Tea": 1.5, "Juice": 3.0, "Smoothie": 4.0,
    "Cake": 3.0, "Cookie": 1.0, "Salad": 5.0, "Sandwich": 4.0,
}
PAYMENTS = ["Credit Card", "Cash", "Digital Wallet"]
LOCATIONS = ["In-store", "Takeaway"]


def corrupt(series, rng, rate, tokens=("ERROR", "UNKNOWN", "")):
    """Replace ~rate of the values with a junk token."""
    s = series.astype(object).copy()
    mask = rng.random(len(s)) < rate
    s[mask] = rng.choice(list(tokens), size=mask.sum())
    return s


def main(n, seed):
    rng = np.random.default_rng(seed)

    items = rng.choice(list(MENU), size=n)
    qty = rng.integers(1, 6, size=n)
    price = np.array([MENU[i] for i in items])
    total = qty * price
    dates = pd.Timestamp("2023-01-01") + pd.to_timedelta(rng.integers(0, 365, size=n), unit="D")

    ids = rng.choice(np.arange(1_000_000, 9_999_999), size=n, replace=False)
    df = pd.DataFrame({
        "Transaction ID": [f"TXN_{i}" for i in ids],
        "Item": items,
        "Quantity": qty.astype(str),
        "Price Per Unit": price.astype(str),
        "Total Spent": total.astype(str),
        "Payment Method": rng.choice(PAYMENTS, size=n),
        "Location": rng.choice(LOCATIONS, size=n),
        "Transaction Date": dates.strftime("%Y-%m-%d"),
    })

    # --- make it dirty -------------------------------------------------------
    df["Item"] = corrupt(df["Item"], rng, 0.06)
    df["Quantity"] = corrupt(df["Quantity"], rng, 0.05)
    df["Price Per Unit"] = corrupt(df["Price Per Unit"], rng, 0.05)
    df["Total Spent"] = corrupt(df["Total Spent"], rng, 0.05)
    df["Payment Method"] = corrupt(df["Payment Method"], rng, 0.20)
    df["Location"] = corrupt(df["Location"], rng, 0.25)
    df["Transaction Date"] = corrupt(df["Transaction Date"], rng, 0.03)

    # ~10% of valid dates switched to day-first format (31/01/2023)
    iso = df["Transaction Date"].astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    flip = iso & (rng.random(n) < 0.10)
    df.loc[flip, "Transaction Date"] = pd.to_datetime(
        df.loc[flip, "Transaction Date"]).dt.strftime("%d/%m/%Y")

    # stray whitespace on some text values
    ws = rng.random(n) < 0.03
    df.loc[ws, "Item"] = df.loc[ws, "Item"].astype(str) + " "

    # ~1.5% exact duplicate rows
    dupes = df.sample(frac=0.015, random_state=seed)
    df = pd.concat([df, dupes], ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df):,} rows to {OUT}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=10_000)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    main(a.rows, a.seed)

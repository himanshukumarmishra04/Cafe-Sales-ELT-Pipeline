# Cafe Sales Analytics Pipeline (ELT with dbt, Snowflake-ready, Power BI)

Turns a messy cafe POS export into a trusted star schema and a dashboard, with automated data-quality tests.

```
 dirty CSV ──(E+L)──► raw.cafe_sales ──(dbt)──► staging.stg_cafe_sales ──(dbt)──► marts: fct_sales + dims + dq_summary ──► Power BI
  (text)               all text, untouched        clean, typed, de-duplicated        star schema                      dashboard
                                                       └──────────── dbt tests run at every layer ────────────┘
```

| Layer | What happens |
|---|---|
| **raw** | CSV loaded exactly as-is (all text). Our audit trail. |
| **staging** | `ERROR`/`UNKNOWN`/blank → NULL, trim text, cast types, parse two date formats, drop duplicate `transaction_id`s, recover a missing value only if the other two are known (qty × price = total). |
| **marts** | `fct_sales` (1 row per transaction) + `dim_product`, `dim_location` (channel: in-store/takeaway), `dim_payment_method`, `dim_date`, and `dq_summary` (raw→fact row funnel). |
| **tests** | 30 schema tests (unique, not_null, accepted_values, relationships) + 3 custom tests (qty × price = revenue, no negatives, fact reconciles with staging). |

Local engine = **DuckDB** (free, no account). The same models run on **Snowflake** (`--target snowflake`).

---

## Run it locally (Windows / Mac / Linux)

Python 3.9–3.12 recommended. Open a terminal **in the `coffee-shop-elt` folder**.

**1. Create a virtual environment and install**

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements.txt
```
Mac / Linux:
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**2. Get raw data and load it (the "EL")**
```bash
python scripts/generate_raw_data.py      # skip if you already have data/raw/dirty_cafe_sales.csv
python scripts/load_raw.py               # -> coffee_shop.duckdb, table raw.cafe_sales
```

**3. Transform + test (the "T")**
```bash
dbt build --profiles-dir .
```
`dbt build` runs models and tests in dependency order and **skips downstream models if a test fails**.
Expected end of output: all green, roughly `PASS=40 WARN=0 ERROR=0 SKIP=0 TOTAL=40` (7 models + 33 tests).
Deprecation warnings about test arguments are harmless.

**4. Export for Power BI and preview**
```bash
python scripts/export_marts.py           # CSVs in data/exports/
python scripts/preview_dashboard.py      # docs/dashboard_preview.png
dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .   # lineage graph in browser
```

### Expected numbers (with the generated file, seed 42)
Raw 10,150 rows → 150 duplicates removed → 10,000 unique → 309 excluded (bad date) + 60 excluded (revenue unrecoverable) → **9,631 rows in `fct_sales`, revenue $84,498**.

---

## If dbt will not install: the fallback runner
```bash
pip install pandas jinja2 pyyaml
python scripts/run_local_sqlite.py
```
Runs the **same model SQL, macros and tests** on SQLite, with the same skip-on-failure behaviour, and writes `data/exports/*.csv`. Good as a backup and for quick checks. Prefer real dbt for your demo.

## Demo: watch a test catch bad data (great for interviews)
1. Open `models/staging/stg_cafe_sales.sql` and delete the line `where d.row_num = 1`.
2. Run `dbt build --profiles-dir .`
3. `unique_stg_cafe_sales_transaction_id` fails (150 rows) and every downstream model is **SKIPPED**, so no bad number reaches the dashboard.
4. Put the line back and re-run: green again.

## Snowflake (optional, needs a free trial account)
1. Run `snowflake/01_setup.sql` in a Snowsight worksheet, then upload the CSV and run `snowflake/02_load_raw.sql`.
2. `pip install dbt-snowflake` and set environment variables: `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD` (optionally `SNOWFLAKE_ROLE`, `SNOWFLAKE_WAREHOUSE`).
3. `dbt build --profiles-dir . --target snowflake`
4. In Power BI use *Get Data → Snowflake* and point at `COFFEE_SHOP.MARTS`.

The Snowflake files and target are written to standard syntax but were not executed in the environment where this project was built. Run once before claiming it.

## Power BI
See `docs/POWERBI_GUIDE.md`. For interview talking points see `docs/INTERVIEW_NOTES.md`.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `dbt: command not found` | Activate the virtual environment (step 1). |
| `Could not find profile named 'coffee_shop_elt'` | Run from the project root and keep `--profiles-dir .` |
| `Table raw.cafe_sales does not exist` | Run `python scripts/load_raw.py` before `dbt build`. |
| `Could not set lock on file ... coffee_shop.duckdb` | Another program has the DB open. Close it (DuckDB shell, notebook, second terminal). |
| `CSV is missing expected columns` | Your CSV must have: Transaction ID, Item, Quantity, Price Per Unit, Total Spent, Payment Method, Location, Transaction Date. |
| Test failure on a **real** dataset | Expected on the first run: read the failing test name, inspect those rows, and decide whether to fix the data rule or the test. |

## Project layout
```
dbt_project.yml  profiles.yml  requirements.txt
models/staging/   sources.yml, stg_cafe_sales.sql, schema.yml
models/marts/     fct_sales, dim_*, dq_summary, schema.yml
macros/           cross_db.sql (cleaning + date helpers), generate_schema_name.sql
tests/            3 custom SQL tests
scripts/          generate_raw_data, load_raw, export_marts, preview_dashboard, run_local_sqlite
snowflake/        01_setup.sql, 02_load_raw.sql
data/raw/         dirty_cafe_sales.csv      data/exports/   mart CSVs for Power BI
```

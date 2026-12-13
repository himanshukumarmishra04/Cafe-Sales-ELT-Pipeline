# Interview notes: Cafe Sales Analytics Pipeline

## Say this accurately
- **Data:** a messy POS-style cafe export (~10k rows) with ERROR/UNKNOWN/blank values, mixed date formats and duplicates. If you use the public Kaggle dirty-cafe file or this generated one, say which.
- **No regions:** the `Location` field is the channel (in-store/takeaway). Never claim "regional performance".
- **"Medallion":** say "raw → staging → marts" (this is the dbt convention). If asked: raw ≈ bronze, staging ≈ silver, marts ≈ gold.
- **Automation:** as delivered, you run `dbt build` yourself. It is *designed* to be scheduled (dbt Cloud, Airflow or GitHub Actions + Power BI scheduled refresh). Only say it runs automatically if you set that up.
- **Engine:** developed on DuckDB locally; Snowflake target included. Only claim Snowflake experience if you ran the `snowflake/` scripts yourself.
- **Test failure stops the pipeline:** true for `dbt build` (downstream models are skipped), as you can demo.

## 60-second pitch
"Raw cafe POS data was messy: junk values, duplicate transactions, two date formats. I built an ELT pipeline: load the CSV untouched, clean and de-duplicate it in a dbt staging layer, then model a star schema, one fact table of transactions plus product, channel, payment and date dimensions. 33 automated tests, including one checking that revenue equals quantity times price and one reconciling fact rows with staging, run on every build and stop bad data from reaching the Power BI dashboard. A data-quality page shows exactly how many rows were removed or recovered and why."

## Be ready to explain (open the file and walk through it)
1. `stg_cafe_sales.sql`: each CTE (typed → deduplicated → completed) and why.
2. Why recover a missing total from qty × price, but never guess a missing date.
3. The **grain** of `fct_sales` (one row per transaction) and why dims use surrogate keys.
4. `schema.yml` tests and what each catches; the 3 custom tests in `tests/`.
5. Why staging = views and marts = tables (`dbt_project.yml`).
6. What `ref()` and `source()` do (dependency graph, lineage).
7. The failing-test demo from the README.

## Questions to expect, short answers
- **Why dbt?** Modular SQL, dependency graph, built-in tests, docs/lineage, Git-friendly.
- **Why a star schema?** Fast, simple BI queries; descriptive attributes live once in dimensions.
- **ELT vs ETL?** Load raw first, transform inside the warehouse; keeps raw for audit and re-runs.
- **Why exclude rows with no date?** A fact row you cannot place in time would silently distort trends; they are counted in `dq_summary` instead.
- **What would you add next?** Incremental models, scheduler + alerts, `dbt snapshots` for price/category history, source freshness checks.

## Make it yours (do at least two before the interview)
- Add a new test (e.g. `price_per_unit` must match the menu price per item).
- Add a model such as `mart_daily_sales` (daily revenue by category).
- Change the generator's dirt rates and watch `dq_summary` change.

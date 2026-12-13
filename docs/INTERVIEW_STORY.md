# 2-Minute Interview Story (STAR)

**Situation.** In many retail and F&B businesses, data is scattered across systems. For a cafe chain, the POS generates raw, messy data. Management wants to know which region is most profitable, but the data team spends most of its time cleaning data and fixing broken reports instead of analyzing it.

**Task.** I set out to build an automated ELT pipeline that cleans raw POS data, organizes it into an optimized structure, and feeds a dashboard, giving regional managers a single source of truth they can trust.

**Action.** I used Snowflake as the cloud warehouse (it scales automatically, no servers to manage) and built the transformations in dbt as modular SQL. I followed a medallion architecture: a staging layer for cleaning (safe type casting, date standardization, de-duplication) and a marts layer with a star schema, one fact table of ~149K transactions and dimensions for stores, products and dates. Crucially, I added automated dbt tests: unique order IDs, no null revenue, referential integrity between facts and dimensions, and a check that revenue equals quantity times price. Power BI connects to the marts layer.

**Result.** Reporting went from manual spreadsheets to an interactive dashboard on trusted data. Managers can see revenue trends (revenue roughly doubled from January to June 2023), compare the three stores and spot the 8-10am peak. The data team trusts the numbers because broken data is caught before it reaches the dashboard.

**Reflection.** A dashboard is only as good as the data behind it. It's not about the flashiest chart; it's about a reliable pipeline. If a test fails, the pipeline stops and the business knows immediately. Data engineering is fundamentally about building trust in the numbers.

---
## Likely follow-up questions
- **Why ELT, not ETL?** The warehouse is cheap and elastic, so load raw first (auditable, replayable) and transform inside it with SQL.
- **Why dbt?** Modular, version-controlled SQL with built-in tests, lineage and docs instead of ad-hoc scripts.
- **Why a star schema?** Fewer joins and simple relationships; BI tools query it fast and it's easy for analysts to understand.
- **Why load everything as VARCHAR?** The load can never fail on a bad value; typing happens in dbt where it's tested.
- **Why are prices in the dimension "current"?** Some products changed price during the period, so the fact keeps the price actually charged.
- **What would you add next?** Incremental models, dbt source freshness, CI (`dbt build` on pull requests), Airflow or Snowflake Tasks for scheduling.
- **Be honest about the data:** the sample file was fairly clean; the pipeline is designed for messier input.

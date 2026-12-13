"""No-dbt fallback runner (stdlib sqlite3 + pandas + jinja2 + pyyaml).

It does what `dbt build` does, locally on SQLite:
  1. loads the raw CSV into a raw table (text columns)
  2. renders every models/*.sql (Jinja: ref / source / macros) and builds them in dependency order
  3. runs the tests from schema.yml (unique, not_null, accepted_values, relationships) and tests/*.sql
  4. skips downstream models when an upstream test fails (like `dbt build`)
  5. exports the marts to data/exports/*.csv

Use it (a) as a backup if dbt will not install, and (b) to verify the SQL logic quickly.
It reads the SAME model files and macros dbt uses (sqlite__ macro variants are only used here).

Run from the project root:  python scripts/run_local_sqlite.py
"""
import re
import sqlite3
import sys
from pathlib import Path

import jinja2
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "raw" / "dirty_cafe_sales.csv"
DB = ROOT / "data" / "local_fallback.sqlite"
EXPORTS = ROOT / "data" / "exports"
MARTS = ["fct_sales", "dim_product", "dim_location", "dim_payment_method", "dim_date", "dq_summary"]
COLS = {
    "Transaction ID": "transaction_id", "Item": "item", "Quantity": "quantity",
    "Price Per Unit": "price_per_unit", "Total Spent": "total_spent",
    "Payment Method": "payment_method", "Location": "location",
    "Transaction Date": "transaction_date",
}


# ---------------------------------------------------------------- Jinja setup
def build_env():
    env = jinja2.Environment(undefined=jinja2.StrictUndefined)
    macros_text = (ROOT / "macros" / "cross_db.sql").read_text()
    holder = {}

    class Adapter:
        @staticmethod
        def dispatch(name, package=None):
            mod = holder["mod"]
            return getattr(mod, f"sqlite__{name}", None) or getattr(mod, f"default__{name}")

    env.globals.update(adapter=Adapter, **{"return": lambda x: x})
    holder["mod"] = env.from_string(macros_text).make_module()
    for name in dir(holder["mod"]):
        if not name.startswith("_") and "__" not in name:
            env.globals[name] = getattr(holder["mod"], name)
    env.globals["config"] = lambda **k: ""
    env.globals["source"] = lambda s, t: f"{s}_{t}"
    env.globals["ref"] = lambda n: n
    return env


def render(env, sql):
    out = env.from_string(sql).render()
    return re.sub(r"\btry_cast\(", "cast(", out)  # SQLite has no try_cast (inputs are pre-cleaned)


# --------------------------------------------------------------------- tests
def generic_test_sql(kind, table, col, cfg):
    if kind == "not_null":
        return f"select {col} from {table} where {col} is null"
    if kind == "unique":
        return f"select {col} from {table} where {col} is not null group by {col} having count(*) > 1"
    if kind == "accepted_values":
        vals = ", ".join("'" + str(v).replace("'", "''") + "'" for v in cfg["values"])
        return f"select {col} from {table} where {col} is not null and {col} not in ({vals})"
    if kind == "relationships":
        to = re.search(r"ref\('(\w+)'\)", cfg["to"]).group(1)
        return (f"select {col} from {table} where {col} is not null "
                f"and {col} not in (select {cfg['field']} from {to})")
    raise ValueError(f"Unsupported test type: {kind}")


def load_schema_tests():
    """{model: [(test_name, sql), ...]}"""
    tests = {}
    for yml in (ROOT / "models").rglob("schema.yml"):
        doc = yaml.safe_load(yml.read_text())
        for model in doc.get("models", []):
            for col in model.get("columns", []):
                for t in (col.get("data_tests") or col.get("tests") or []):
                    kind, cfg = (t, {}) if isinstance(t, str) else next(iter(t.items()))
                    name = f"{kind}_{model['name']}_{col['name']}"
                    tests.setdefault(model["name"], []).append(
                        (name, generic_test_sql(kind, model["name"], col["name"], cfg)))
    return tests


# ---------------------------------------------------------------------- main
def main():
    if not CSV.exists():
        sys.exit(f"{CSV} not found. Run: python scripts/generate_raw_data.py")

    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)

    # 1) extract + load (raw, all text)
    df = pd.read_csv(CSV, dtype=str, keep_default_na=False, na_values=[""]).rename(columns=COLS)
    df[list(COLS.values())].to_sql("raw_cafe_sales", con, index=False)
    print(f"[load]  raw_cafe_sales: {len(df):,} rows\n")

    # 2) discover models + dependency order
    env = build_env()
    models = {p.stem: p.read_text() for p in sorted((ROOT / "models").rglob("*.sql"))}
    deps = {m: set(re.findall(r"ref\(\s*'(\w+)'\s*\)", s)) for m, s in models.items()}
    order, seen = [], set()

    def visit(m):
        if m in seen:
            return
        seen.add(m)
        for d in deps[m]:
            visit(d)
        order.append(m)

    for m in models:
        visit(m)

    schema_tests = load_schema_tests()
    bad, built = set(), set()  # bad = failed or skipped
    passed = failed = skipped = 0

    # 3) build models, then their tests (like `dbt build`)
    for m in order:
        if deps[m] & bad:
            print(f"SKIP    model {m}  (upstream failure)")
            bad.add(m)
            skipped += 1
            continue
        sql = render(env, models[m])
        con.execute(f"drop table if exists {m}")
        con.execute(f"create table {m} as {sql}")
        n = con.execute(f"select count(*) from {m}").fetchone()[0]
        print(f"OK      model {m}  ({n:,} rows)")
        built.add(m)
        for name, tsql in schema_tests.get(m, []):
            n_bad = len(con.execute(tsql).fetchall())
            if n_bad == 0:
                passed += 1
                print(f"  PASS  {name}")
            else:
                failed += 1
                bad.add(m)
                print(f"  FAIL  {name}  ({n_bad} failing rows)")

    # singular tests (tests/*.sql)
    for p in sorted((ROOT / "tests").glob("*.sql")):
        needs = set(re.findall(r"ref\(\s*'(\w+)'\s*\)", p.read_text()))
        if needs & bad or not needs <= built:
            print(f"SKIP    test {p.stem}  (upstream failure)")
            skipped += 1
            continue
        n_bad = len(con.execute(render(env, p.read_text())).fetchall())
        if n_bad == 0:
            passed += 1
            print(f"  PASS  {p.stem}")
        else:
            failed += 1
            print(f"  FAIL  {p.stem}  ({n_bad} failing rows)")

    # 5) export marts
    if not (bad & set(MARTS)):
        EXPORTS.mkdir(parents=True, exist_ok=True)
        for t in MARTS:
            pd.read_sql_query(f"select * from {t}", con).to_csv(EXPORTS / f"{t}.csv", index=False)
        print(f"\n[export] marts written to {EXPORTS.relative_to(ROOT)}/")

    con.close()
    print(f"\nDone. PASS={passed}  FAIL={failed}  SKIPPED={skipped}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

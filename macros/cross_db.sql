{# ---------------------------------------------------------------------------
   Small cross-database helpers.
   dbt picks duckdb__ / snowflake__ / default__ automatically via adapter.dispatch.
   The sqlite__ versions are used ONLY by scripts/run_local_sqlite.py (the no-dbt
   fallback runner); real dbt never calls them.
--------------------------------------------------------------------------- #}

{# ---- text / number cleaning (portable) ---- #}
{% macro clean_text(col) -%}
case when {{ col }} is null or upper(trim({{ col }})) in ('', 'ERROR', 'UNKNOWN') then null else trim({{ col }}) end
{%- endmacro %}

{% macro clean_decimal(col) -%}
case when {{ col }} is null or upper(trim({{ col }})) in ('', 'ERROR', 'UNKNOWN') then null else try_cast(trim({{ col }}) as decimal(10,2)) end
{%- endmacro %}

{# ---- parse messy date strings: ISO (2023-01-31) or day-first (31/01/2023) ---- #}
{% macro parse_date(col) -%}
{{ return(adapter.dispatch('parse_date', 'coffee_shop_elt')(col)) }}
{%- endmacro %}

{% macro default__parse_date(col) -%}
cast(coalesce(try_strptime(trim({{ col }}), '%Y-%m-%d'), try_strptime(trim({{ col }}), '%d/%m/%Y')) as date)
{%- endmacro %}

{% macro snowflake__parse_date(col) -%}
coalesce(try_to_date(trim({{ col }}), 'YYYY-MM-DD'), try_to_date(trim({{ col }}), 'DD/MM/YYYY'))
{%- endmacro %}

{% macro sqlite__parse_date(col) -%}
case
    when trim({{ col }}) glob '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]' then date(trim({{ col }}))
    when trim({{ col }}) glob '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'
        then date(substr(trim({{ col }}), 7, 4) || '-' || substr(trim({{ col }}), 4, 2) || '-' || substr(trim({{ col }}), 1, 2))
end
{%- endmacro %}

{# ---- date parts ---- #}
{% macro date_part(part, col) -%}
{{ return(adapter.dispatch('date_part', 'coffee_shop_elt')(part, col)) }}
{%- endmacro %}

{% macro default__date_part(part, col) -%}
extract({{ part }} from {{ col }})
{%- endmacro %}

{% macro sqlite__date_part(part, col) -%}
{%- if part == 'year' -%}cast(strftime('%Y', {{ col }}) as integer)
{%- elif part == 'month' -%}cast(strftime('%m', {{ col }}) as integer)
{%- elif part == 'quarter' -%}((cast(strftime('%m', {{ col }}) as integer) - 1) / 3 + 1)
{%- endif -%}
{%- endmacro %}

{% macro iso_dow(col) -%}
{{ return(adapter.dispatch('iso_dow', 'coffee_shop_elt')(col)) }}
{%- endmacro %}

{% macro default__iso_dow(col) -%}
isodow({{ col }})
{%- endmacro %}

{% macro snowflake__iso_dow(col) -%}
dayofweekiso({{ col }})
{%- endmacro %}

{% macro sqlite__iso_dow(col) -%}
((cast(strftime('%w', {{ col }}) as integer) + 6) % 7 + 1)
{%- endmacro %}

{% macro month_start(col) -%}
{{ return(adapter.dispatch('month_start', 'coffee_shop_elt')(col)) }}
{%- endmacro %}

{% macro default__month_start(col) -%}
cast(date_trunc('month', {{ col }}) as date)
{%- endmacro %}

{% macro sqlite__month_start(col) -%}
date({{ col }}, 'start of month')
{%- endmacro %}

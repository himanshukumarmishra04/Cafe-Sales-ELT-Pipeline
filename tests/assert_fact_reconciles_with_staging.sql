-- Fails if the fact table lost or gained rows relative to staging (e.g. a bad join).
select fct_rows, expected_rows
from (
    select
        (select count(*) from {{ ref('fct_sales') }}) as fct_rows,
        (select count(*) from {{ ref('stg_cafe_sales') }}
          where transaction_date is not null and total_spent is not null) as expected_rows
) t
where fct_rows <> expected_rows

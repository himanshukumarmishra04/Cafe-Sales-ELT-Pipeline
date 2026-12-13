-- Singular test: staging may drop duplicates/bad keys, but never more than 1% of raw rows.
select raw_rows, stg_rows
from (
    select
        (select count(*) from {{ source('raw', 'coffee_sales') }}) as raw_rows,
        (select count(*) from {{ ref('stg_coffee_sales') }})       as stg_rows
)
where stg_rows < raw_rows * 0.99

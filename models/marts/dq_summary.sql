-- Data-quality funnel: how many raw rows survived each step and why others were excluded.
-- Feed this to a "Data Quality" page in Power BI.

select 1 as sort_order, 'Raw rows loaded' as metric,
       (select count(*) from {{ source('raw', 'cafe_sales') }}) as row_count
union all
select 2, 'Duplicate or ID-less rows removed',
       (select count(*) from {{ source('raw', 'cafe_sales') }}) - (select count(*) from {{ ref('stg_cafe_sales') }})
union all
select 3, 'Unique transactions in staging',
       (select count(*) from {{ ref('stg_cafe_sales') }})
union all
select 4, 'Excluded: missing or invalid date',
       (select count(*) from {{ ref('stg_cafe_sales') }} where transaction_date is null)
union all
select 5, 'Excluded: revenue unrecoverable',
       (select count(*) from {{ ref('stg_cafe_sales') }} where transaction_date is not null and total_spent is null)
union all
select 6, 'Rows in fct_sales',
       (select count(*) from {{ ref('fct_sales') }})
union all
select 7, 'Rows with a recovered value (qty x price = total)',
       (select count(*) from {{ ref('fct_sales') }} where had_missing_value)

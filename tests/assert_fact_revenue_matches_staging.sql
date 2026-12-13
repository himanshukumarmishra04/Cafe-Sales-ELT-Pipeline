-- Singular test: fails (returns a row) if the mart total drifts from staging.
select s.total as staging_total, f.total as fact_total
from (select sum(revenue) as total from {{ ref('stg_coffee_sales') }}) s
cross join (select sum(revenue) as total from {{ ref('fact_sales') }}) f
where abs(s.total - f.total) > 0.01

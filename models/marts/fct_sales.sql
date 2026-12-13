-- Fact table. Grain: one row per transaction (transaction_id).
-- Only rows with a valid date and a known revenue are included; the rest are counted in dq_summary.

with sales as (

    select *
    from {{ ref('stg_cafe_sales') }}
    where transaction_date is not null
      and total_spent is not null

)

select
    s.transaction_id,
    s.transaction_date          as date_day,
    p.product_key,
    l.location_key,
    m.payment_method_key,
    s.quantity,
    s.price_per_unit,
    s.total_spent               as revenue,
    s.had_missing_value
from sales s
join {{ ref('dim_product') }}        p on p.item_name           = coalesce(s.item, 'Unknown')
join {{ ref('dim_location') }}       l on l.location_name       = coalesce(s.location, 'Unknown')
join {{ ref('dim_payment_method') }} m on m.payment_method_name = coalesce(s.payment_method, 'Unknown')

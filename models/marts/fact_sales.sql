-- Grain: one row per transaction line (transaction_id).
select
    transaction_id,
    transaction_date                            as date_key,
    transaction_time,
    hour(transaction_time)                      as hour_of_day,
    store_id,
    product_id,
    transaction_qty                             as quantity,
    unit_price,
    revenue
from {{ ref('stg_coffee_sales') }}

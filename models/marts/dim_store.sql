select distinct
    store_id,
    store_location
from {{ ref('stg_coffee_sales') }}
qualify row_number() over (partition by store_id order by transaction_date desc) = 1

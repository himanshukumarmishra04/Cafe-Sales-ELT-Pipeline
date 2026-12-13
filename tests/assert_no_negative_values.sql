-- Fails if any revenue, quantity or price is negative.
select transaction_id, revenue, quantity, price_per_unit
from {{ ref('fct_sales') }}
where revenue < 0 or quantity < 0 or price_per_unit < 0

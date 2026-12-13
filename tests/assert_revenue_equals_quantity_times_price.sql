-- Fails (returns rows) if revenue != quantity x price_per_unit anywhere in the fact table.
select transaction_id, revenue, quantity, price_per_unit
from {{ ref('fct_sales') }}
where quantity is not null
  and price_per_unit is not null
  and abs(revenue - quantity * price_per_unit) > 0.02

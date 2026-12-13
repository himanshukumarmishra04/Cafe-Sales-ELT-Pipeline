with methods as (

    select distinct coalesce(payment_method, 'Unknown') as payment_method_name
    from {{ ref('stg_cafe_sales') }}

)

select
    row_number() over (order by payment_method_name) as payment_method_key,
    payment_method_name
from methods

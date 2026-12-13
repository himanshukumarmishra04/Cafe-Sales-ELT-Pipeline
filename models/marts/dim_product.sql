with items as (

    select distinct coalesce(item, 'Unknown') as item_name
    from {{ ref('stg_cafe_sales') }}

)

select
    row_number() over (order by item_name) as product_key,
    item_name,
    case
        when item_name in ('Coffee', 'Tea', 'Juice', 'Smoothie') then 'Beverage'
        when item_name in ('Cake', 'Cookie', 'Salad', 'Sandwich') then 'Food'
        else 'Unknown'
    end as product_category
from items

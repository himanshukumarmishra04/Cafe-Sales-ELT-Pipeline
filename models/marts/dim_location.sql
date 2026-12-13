-- "Location" in this dataset is the sales channel (In-store vs Takeaway), not a geographic region.
with locations as (

    select distinct coalesce(location, 'Unknown') as location_name
    from {{ ref('stg_cafe_sales') }}

)

select
    row_number() over (order by location_name) as location_key,
    location_name
from locations

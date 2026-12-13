/*
  Staging (Silver): one clean row per transaction.
  - safe type casting (TRY_ functions return NULL instead of failing)
  - multi-format date parsing
  - whitespace trimmed, blanks -> NULL
  - duplicate orders removed (latest load wins)
  - rows with no usable transaction_id or date are dropped
*/
with source as (

    select * from {{ source('raw', 'coffee_sales') }}

),

typed as (

    select
        try_to_number(trim(transaction_id))                 as transaction_id,
        coalesce(
            try_to_date(trim(transaction_date), 'YYYY-MM-DD'),
            try_to_date(trim(transaction_date), 'DD/MM/YYYY'),
            try_to_date(trim(transaction_date), 'MM/DD/YYYY')
        )                                                   as transaction_date,
        try_to_time(trim(transaction_time))                 as transaction_time,
        try_to_number(trim(transaction_qty))                as transaction_qty,
        try_to_number(trim(store_id))                       as store_id,
        nullif(trim(store_location), '')                    as store_location,
        try_to_number(trim(product_id))                     as product_id,
        try_to_decimal(trim(unit_price), 10, 2)             as unit_price,
        nullif(trim(product_category), '')                  as product_category,
        nullif(trim(product_type), '')                      as product_type,
        nullif(trim(product_detail), '')                    as product_detail,
        _loaded_at
    from source

),

deduplicated as (

    select *
    from typed
    where transaction_id is not null
      and transaction_date is not null
    qualify row_number() over (
        partition by transaction_id
        order by _loaded_at desc
    ) = 1

)

select
    transaction_id,
    transaction_date,
    transaction_time,
    transaction_qty,
    store_id,
    store_location,
    product_id,
    unit_price,
    transaction_qty * unit_price    as revenue,
    product_category,
    product_type,
    product_detail
from deduplicated

-- Staging: clean, type and de-duplicate the raw POS export. One row per transaction_id.
-- No business logic here beyond making the data trustworthy.

with source as (

    select * from {{ source('raw', 'cafe_sales') }}

),

typed as (

    select
        {{ clean_text('transaction_id') }}                  as transaction_id,
        {{ clean_text('item') }}                            as item,
        cast({{ clean_decimal('quantity') }} as integer)    as quantity,
        {{ clean_decimal('price_per_unit') }}               as price_per_unit,
        {{ clean_decimal('total_spent') }}                  as total_spent,
        {{ clean_text('payment_method') }}                  as payment_method,
        {{ clean_text('location') }}                        as location,
        {{ parse_date('transaction_date') }}                as transaction_date
    from source

),

deduplicated as (

    select
        typed.*,
        row_number() over (
            partition by transaction_id
            order by transaction_date
        ) as row_num
    from typed
    where transaction_id is not null

),

completed as (

    -- Recover a missing value only when the other two are known (quantity x price = total).
    select
        d.transaction_id,
        d.item,
        coalesce(
            d.quantity,
            case when d.price_per_unit > 0
                 then cast(round(d.total_spent * 1.0 / d.price_per_unit) as integer) end
        )                                                   as quantity,
        coalesce(
            d.price_per_unit,
            case when d.quantity > 0
                 then round(d.total_spent * 1.0 / d.quantity, 2) end
        )                                                   as price_per_unit,
        coalesce(d.total_spent, d.quantity * d.price_per_unit) as total_spent,
        d.payment_method,
        d.location,
        d.transaction_date,
        case when d.quantity is null or d.price_per_unit is null or d.total_spent is null
             then true else false end                       as had_missing_value
    from deduplicated d
    where d.row_num = 1

)

select * from completed

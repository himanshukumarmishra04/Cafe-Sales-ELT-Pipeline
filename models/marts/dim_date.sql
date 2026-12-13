with dates as (

    select distinct transaction_date as date_day
    from {{ ref('stg_cafe_sales') }}
    where transaction_date is not null

)

select
    date_day,
    {{ date_part('year', 'date_day') }}     as year_number,
    {{ date_part('quarter', 'date_day') }}  as quarter_number,
    {{ date_part('month', 'date_day') }}    as month_number,
    case {{ date_part('month', 'date_day') }}
        when 1 then 'January'   when 2 then 'February' when 3 then 'March'
        when 4 then 'April'     when 5 then 'May'      when 6 then 'June'
        when 7 then 'July'      when 8 then 'August'   when 9 then 'September'
        when 10 then 'October'  when 11 then 'November' when 12 then 'December'
    end                                     as month_name,
    {{ month_start('date_day') }}           as month_start,
    {{ iso_dow('date_day') }}               as day_of_week_number,
    case {{ iso_dow('date_day') }}
        when 1 then 'Monday'   when 2 then 'Tuesday'  when 3 then 'Wednesday'
        when 4 then 'Thursday' when 5 then 'Friday'   when 6 then 'Saturday'
        when 7 then 'Sunday'
    end                                     as day_name,
    case when {{ iso_dow('date_day') }} in (6, 7) then true else false end as is_weekend
from dates

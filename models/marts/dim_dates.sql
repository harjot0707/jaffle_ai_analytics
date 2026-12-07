-- models/marts/dim_dates.sql

with dates as (
    select distinct order_date as date_day
    from {{ ref('stg_orders') }}
)

select
    date_day,
    extract(year from date_day)  as year,
    extract(month from date_day) as month,
    extract(day from date_day)   as day,
    extract(dow from date_day)   as day_of_week,
    extract(quarter from date_day) as quarter
from dates
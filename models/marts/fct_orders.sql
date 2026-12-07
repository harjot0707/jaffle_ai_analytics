-- models/marts/fct_orders.sql

with payments as (
    select
        order_id,
        sum(amount) as order_total
    from {{ ref('stg_payments') }}
    group by order_id
),

orders as (
    select
        order_id,
        customer_id,
        order_date,
        status
    from {{ ref('stg_orders') }}
)

select
    orders.order_id,
    orders.customer_id,
    orders.order_date,
    orders.status,
    coalesce(payments.order_total, 0) as order_total
from orders
left join payments
    on orders.order_id = payments.order_id
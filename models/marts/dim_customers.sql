-- models/marts/dim_customers.sql

with customers as (
    select
        customer_id,
        first_name,
        last_name
    from {{ ref('stg_customers') }}
),

orders as (
    select
        customer_id,
        count(*) as lifetime_orders,
        min(order_date) as first_order_date,
        max(order_date) as most_recent_order_date
    from {{ ref('stg_orders') }}
    group by customer_id
),

customer_payments as (
    select
        o.customer_id,
        sum(p.amount) as lifetime_value
    from {{ ref('stg_payments') }} p
    join {{ ref('stg_orders') }} o
        on p.order_id = o.order_id
    group by o.customer_id
)

select
    customers.customer_id,
    customers.first_name,
    customers.last_name,
    orders.lifetime_orders,
    orders.first_order_date,
    orders.most_recent_order_date,
    coalesce(customer_payments.lifetime_value, 0) as lifetime_value
from customers
left join orders
    on customers.customer_id = orders.customer_id
left join customer_payments
    on customers.customer_id = customer_payments.customer_id

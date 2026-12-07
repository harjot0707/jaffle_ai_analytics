-- models/staging/stg_orders.sql

select
	id as order_id,
	user_id as customer_id,
	order_date::date as order_date,
	status
from {{ ref('raw_orders') }}



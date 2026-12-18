select
    user_id,
    count(*) as delivered_orders,
    count_if(is_first_order) as first_orders,
    count_if(is_repeat_order) as repeat_orders,
    count(distinct customer_order_number) as unique_order_numbers,
    max(customer_order_number) as max_order_number

from {{ ref('fct_customer_orders') }}

where is_delivered = true

group by user_id

having count_if(is_first_order) != 1

    or count_if(is_repeat_order) != count(*) - 1

    or count(distinct customer_order_number) != count(*)

    or max(customer_order_number) != count(*)
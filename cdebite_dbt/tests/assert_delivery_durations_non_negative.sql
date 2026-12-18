select
    order_id,
    order_processing_minutes,
    preparation_to_pickup_minutes,
    courier_transit_minutes,
    total_delivery_minutes,
    cancellation_minutes

from {{ ref('fct_order_delivery_performance') }}

where order_processing_minutes < 0
    or preparation_to_pickup_minutes < 0
    or courier_transit_minutes < 0
    or total_delivery_minutes < 0
    or cancellation_minutes < 0
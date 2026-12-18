with orders as (

    select *
    from {{ ref('stg_postgres__orders') }}

),

restaurants as (

    select *
    from {{ ref('dim_restaurants') }}

),

gps as (

    select *
    from {{ ref('int_gps_pings_aggregated_to_orders') }}

),

courier_costs as (

    select *
    from {{ ref('int_orders_with_courier_costs') }}

),

joined as (

    select
        orders.order_id,
        orders.user_id,
        orders.restaurant_id,
        orders.courier_id,
        orders.order_status,

        orders.placed_at,
        orders.preparing_at,
        orders.picked_up_at,
        orders.delivered_at,
        orders.cancelled_at,

        cast(
            convert_timezone('Europe/Lisbon', orders.placed_at)
            as date
        ) as order_date,

        hour(
            convert_timezone('Europe/Lisbon', orders.placed_at)
        ) as order_hour,

        restaurants.avg_prep_time_mins
            as expected_preparation_minutes,

        courier_costs.shift_id,
        courier_costs.shift_coverage_status,

        coalesce(gps.gps_ping_count, 0)
            as gps_ping_count,

        gps.avg_speed_kmh,
        gps.avg_transit_speed_kmh,
        gps.max_speed_kmh,
        gps.avg_gps_accuracy_m,
        gps.gps_observation_minutes

    from orders

    left join restaurants
        on orders.restaurant_id = restaurants.restaurant_id

    left join gps
        on orders.order_id = gps.order_id

    left join courier_costs
        on orders.order_id = courier_costs.order_id

),

calculated as (

    select
        *,

        datediff(second, placed_at, preparing_at) / 60.0
            as order_processing_minutes,

        datediff(second, preparing_at, picked_up_at) / 60.0
            as preparation_to_pickup_minutes,

        datediff(second, picked_up_at, delivered_at) / 60.0
            as courier_transit_minutes,

        datediff(second, placed_at, delivered_at) / 60.0
            as total_delivery_minutes,

        datediff(second, placed_at, cancelled_at) / 60.0
            as cancellation_minutes,

        case
            when order_status = 'delivered' then true
            else false
        end as is_delivered,

        case
            when order_status = 'cancelled' then true
            else false
        end as is_cancelled,

        case
            when gps_ping_count > 0 then true
            else false
        end as has_gps_data

    from joined

),

final as (

    select
        *,

        preparation_to_pickup_minutes
            - expected_preparation_minutes
            as preparation_variance_minutes,

        case
            when preparation_to_pickup_minutes is null
                or expected_preparation_minutes is null
                then 'not_available'

            when preparation_to_pickup_minutes
                > expected_preparation_minutes
                then 'above_expected'

            else 'within_expected'

        end as preparation_performance_status

    from calculated

)

select * from final

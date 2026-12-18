with orders as (

    select
        order_id,
        courier_id,
        order_status,
        picked_up_at,
        delivered_at,

        convert_timezone(
            'Europe/Lisbon', picked_up_at
        )::timestamp_ntz as pickup_local_ts

    from {{ ref('stg_postgres__orders') }}

),

shifts as (

    select
        shift_id,
        courier_id,
        shift_start_ts,
        shift_end_ts,
        base_hourly_rate,
        peak_bonus_per_order,

        datediff(
            second,
            shift_start_ts,
            shift_end_ts
        ) / 3600.0 as shift_hours,

        (
            datediff(
                second,
                shift_start_ts,
                shift_end_ts
            ) / 3600.0
        ) * base_hourly_rate as shift_labour_cost

    from {{ ref('stg_google_sheets__courier_shifts_incentives') }}

),

matched_orders as (

    select
        orders.*,

        shifts.shift_id,
        shifts.shift_hours,
        shifts.base_hourly_rate,
        shifts.peak_bonus_per_order,
        shifts.shift_labour_cost

    from orders

    left join shifts
        on orders.courier_id = shifts.courier_id
        and orders.pickup_local_ts >= shifts.shift_start_ts
        and orders.pickup_local_ts < shifts.shift_end_ts
        and orders.order_status = 'delivered'

),

shift_order_counts as (

    select
        shift_id,
        count(*) as delivered_orders_in_shift

    from matched_orders

    where shift_id is not null

    group by shift_id

),

coverage as (

    select
        orders.order_id,

        count(shifts.shift_id) as courier_shift_count,

        count_if(
            orders.pickup_local_ts::date
                between shifts.shift_start_ts::date
                    and shifts.shift_end_ts::date
        ) as same_day_shift_count

    from orders

    left join shifts
        on orders.courier_id = shifts.courier_id

    where orders.order_status = 'delivered'

    group by orders.order_id

),

final as (

    select
        matched_orders.*,

        shift_order_counts.delivered_orders_in_shift,

        matched_orders.shift_labour_cost
            / nullif(
                shift_order_counts.delivered_orders_in_shift,
                0
            ) as allocated_labour_cost,

        case
            when matched_orders.order_status != 'delivered'
                then 'not_delivered'

            when matched_orders.shift_id is not null
                then 'matched_shift'

            when coverage.courier_shift_count = 0
                then 'no_courier_shift_records'

            when coverage.same_day_shift_count > 0
                then 'outside_recorded_shift_hours'

            else 'no_shift_on_pickup_date'

        end as shift_coverage_status,

        case
            when matched_orders.shift_id is not null
                then true
            else false
        end as has_allocated_labour_cost

    from matched_orders

    left join shift_order_counts
        on matched_orders.shift_id = shift_order_counts.shift_id

    left join coverage
        on matched_orders.order_id = coverage.order_id

)

select * from final
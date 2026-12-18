with shifts as (

    select *
    from {{ ref('stg_google_sheets__courier_shifts_incentives') }}

),

courier_costs as (

    select *
    from {{ ref('int_orders_with_courier_costs') }}

    where shift_id is not null

),

orders_by_shift as (

    select
        shift_id,
        count(distinct order_id) as delivered_order_count,
        sum(allocated_labour_cost) as allocated_labour_cost

    from courier_costs

    group by shift_id

),

joined as (

    select
        shifts.shift_id,
        shifts.courier_id,
        shifts.city,
        shifts.vehicle_type,

        shifts.shift_start_ts,
        shifts.shift_end_ts,

        cast(shifts.shift_start_ts as date)
            as shift_date,

        shifts.base_hourly_rate,
        shifts.peak_bonus_per_order,

        datediff(
            second,
            shifts.shift_start_ts,
            shifts.shift_end_ts
        ) / 3600.0 as shift_hours,

        coalesce(orders_by_shift.delivered_order_count, 0)
            as delivered_order_count,

        coalesce(orders_by_shift.allocated_labour_cost, 0)
            as allocated_labour_cost

    from shifts

    left join orders_by_shift
        on shifts.shift_id = orders_by_shift.shift_id

),

calculated as (

    select
        *,

        shift_hours * base_hourly_rate
            as shift_labour_cost,

        delivered_order_count / nullif(shift_hours, 0)
            as delivered_orders_per_hour,

        case
            when delivered_order_count > 0 then true
            else false
        end as has_matched_deliveries

    from joined

),

final as (

    select
        *,

        round(
            shift_labour_cost - allocated_labour_cost,
            2
        ) as unallocated_labour_cost,

        shift_labour_cost
            / nullif(delivered_order_count, 0)
            as labour_cost_per_order,

        case
            when delivered_order_count > 0
                then 'matched_deliveries'

            else 'no_matched_deliveries'

        end as shift_activity_status

    from calculated

)

select * from final
with app_events as (

    select *
    from {{ ref('stg_s3__app_events') }}
    where session_id is not null

),

sessions as (

    select
        session_id,
        max(user_id) as user_id,
        max(order_id) as order_id,

        count(*) as event_count,

        min(event_timestamp) as session_started_at,
        max(event_timestamp) as session_ended_at,

        min(case
            when event_name = 'app_opened'
            then event_timestamp
        end) as app_opened_at,

        min(case
            when event_name = 'restaurant_viewed'
            then event_timestamp
        end) as restaurant_viewed_at,

        min(case
            when event_name = 'item_added'
            then event_timestamp
        end) as item_added_at,

        min(case
            when event_name = 'checkout_started'
            then event_timestamp
        end) as checkout_started_at,

        min(case
            when event_name = 'order_placed'
            then event_timestamp
        end) as order_placed_at

    from app_events

    group by session_id

),

final as (

    select
        *,

        datediff(
            second,
            session_started_at,
            session_ended_at
        ) as session_duration_seconds,

        order_placed_at is not null as is_converted,

        case
            when app_opened_at <= restaurant_viewed_at
                and restaurant_viewed_at <= item_added_at
                and item_added_at <= checkout_started_at
                and checkout_started_at <= order_placed_at
            then true
            else false
        end as is_complete_funnel,

        case
            when order_placed_at is not null
                then 'order_placed'
            when checkout_started_at is not null
                then 'checkout_started'
            when item_added_at is not null
                then 'item_added'
            when restaurant_viewed_at is not null
                then 'restaurant_viewed'
            when app_opened_at is not null
                then 'app_opened'
            else 'unknown'
        end as furthest_observed_stage

    from sessions

)

select * from final
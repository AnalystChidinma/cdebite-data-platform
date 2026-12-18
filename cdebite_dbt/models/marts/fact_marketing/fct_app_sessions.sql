with sessions as (

    select *
    from {{ ref('int_app_session_funnel') }}

),

final as (

    select
        session_id,
        user_id,
        order_id,

        cast(
            convert_timezone(
                'Europe/Lisbon', session_started_at
            ) as date
        ) as session_date,

        session_started_at,
        session_ended_at,

        app_opened_at,
        restaurant_viewed_at,
        item_added_at,
        checkout_started_at,
        order_placed_at,

        event_count,

        session_duration_seconds,

        session_duration_seconds / 60.0
            as session_duration_minutes,

        datediff(
            second,
            app_opened_at,
            restaurant_viewed_at
        ) as browsing_start_seconds,

        datediff(
            second,
            restaurant_viewed_at,
            item_added_at
        ) as restaurant_to_item_seconds,

        datediff(
            second,
            item_added_at,
            checkout_started_at
        ) as item_to_checkout_seconds,

        datediff(
            second,
            checkout_started_at,
            order_placed_at
        ) as checkout_to_order_seconds,

        datediff(
            second,
            app_opened_at,
            order_placed_at
        ) as app_to_order_seconds,

        app_opened_at is not null
            as has_app_opened,

        restaurant_viewed_at is not null
            as has_restaurant_viewed,

        item_added_at is not null
            as has_item_added,

        checkout_started_at is not null
            as has_checkout_started,

        is_converted,
        is_complete_funnel,
        furthest_observed_stage,

        case
            when is_converted and is_complete_funnel
                then 'converted_complete_funnel'

            when is_converted and not is_complete_funnel
                then 'converted_incomplete_funnel'

            else 'not_converted'

        end as session_outcome

    from sessions

)

select * from final
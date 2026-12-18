select
    session_id,
    event_count,
    session_duration_seconds,
    is_converted,
    is_complete_funnel,
    order_placed_at

from {{ ref('fct_app_sessions') }}

where session_duration_seconds < 0

    or event_count <= 0

    or (
        is_complete_funnel
        and not is_converted
    )

    or (
        is_converted
        and order_placed_at is null
    )

    or (
        not is_converted
        and order_placed_at is not null
    )
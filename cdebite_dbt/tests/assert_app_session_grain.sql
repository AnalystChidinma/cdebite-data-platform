select
    session_id,
    count(distinct user_id) as user_count,
    count(distinct order_id) as order_count

from {{ ref('stg_s3__app_events') }}

where session_id is not null

group by session_id

having count(distinct user_id) > 1
    or count(distinct order_id) > 1
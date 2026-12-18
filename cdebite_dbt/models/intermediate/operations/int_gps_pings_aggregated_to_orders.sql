with gps_pings as (

    select *
    from {{ ref('stg_s3__driver_gps_pings') }}

    where order_id is not null

),

aggregated as (

    select
        order_id,

        count(*) as gps_ping_count,

        count(distinct courier_id) as courier_count,

        count(
            case when courier_status = 'delivering'
                then 1 end
        ) as delivering_ping_count,

        min(ping_timestamp) as first_gps_ping_at,

        max(ping_timestamp) as last_gps_ping_at,

        round(avg(speed_kmh), 2) as avg_speed_kmh,

        round(
            avg(
                case when courier_status = 'delivering'
                    then speed_kmh end
            ),
            2
        ) as avg_transit_speed_kmh,

        max(speed_kmh) as max_speed_kmh,

        round(avg(accuracy_m), 2) as avg_gps_accuracy_m,

        datediff(
            second,
            min(ping_timestamp),
            max(ping_timestamp)
        ) / 60.0 as gps_observation_minutes

    from gps_pings

    group by order_id

)

select * from aggregated
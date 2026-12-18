with source as (

    select * from {{ source('s3', 'driver_gps_pings') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by ping_id
        order by
            received_at desc nulls last,
            _ingested_at desc,
            _source_file desc
    ) = 1

),

renamed as (

    select
        ping_id,
        courier_id,
        order_id,
        ping_timestamp,
        received_at,
        latitude,
        longitude,
        speed_kmh,
        heading_deg,
        accuracy_m,
        lower(trim(courier_status)) as courier_status,
        battery_pct,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
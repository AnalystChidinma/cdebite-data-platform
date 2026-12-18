with source as (

    select * from {{ source('s3', 'app_events') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by event_id
        order by
            ingested_at desc nulls last,
            _ingested_at desc,
            _source_file desc
    ) = 1

),

renamed as (

    select
        event_id,
        session_id,
        user_id,
        order_id,
        restaurant_id,
        lower(trim(event_name)) as event_name,
        event_timestamp,
        ingested_at,
        nullif(upper(trim(promo_code)), '') as promo_code,
        lower(trim(device_platform)) as device_platform,
        trim(app_version) as app_version,
        trim(city) as city,
        try_parse_json(event_properties) as event_properties,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
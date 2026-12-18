with source as (

    select * from {{ source('google_sheets', 'courier_shifts_incentives') }}

),

latest_snapshot as (

    select *
    from source

    where _source_file = (
        select max(_source_file)
        from source
    )

),

renamed as (

    select
        shift_id,
        courier_id,
        trim(city) as city,
        lower(trim(vehicle_type)) as vehicle_type,
        shift_start_ts,
        shift_end_ts,
        cast(base_hourly_rate as number(18, 2)) as base_hourly_rate,
        cast(peak_bonus_per_order as number(18, 2)) as peak_bonus_per_order,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
with source as (

    select * from {{ source('postgres', 'couriers') }}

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
        courier_id,
        trim(full_name) as full_name,
        trim(phone_number) as phone_number,
        trim(city) as city,
        lower(trim(vehicle_type)) as vehicle_type,
        created_at,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
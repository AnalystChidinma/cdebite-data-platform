with source as (

    select * from {{ source('postgres', 'restaurants') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by restaurant_id
        order by updated_at desc, _ingested_at desc, _source_file desc
    ) = 1

),

renamed as (

    select
        restaurant_id,
        trim(restaurant_name) as restaurant_name,
        lower(trim(cuisine_type)) as cuisine_type,
        trim(city) as city,
        trim(street_address) as street_address,
        latitude,
        longitude,
        avg_prep_time_mins,
        is_active,
        created_at,
        updated_at,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
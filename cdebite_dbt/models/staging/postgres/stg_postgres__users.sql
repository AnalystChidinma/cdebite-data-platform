with source as (

    select * from {{ source('postgres', 'users') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by user_id
        order by updated_at desc, _ingested_at desc, _source_file desc
    ) = 1

),

renamed as (

    select
        user_id,
        trim(full_name) as full_name,
        lower(trim(email)) as email,
        trim(phone_number) as phone_number,
        trim(city) as city,
        signup_at,
        lower(trim(account_status)) as account_status,
        updated_at,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
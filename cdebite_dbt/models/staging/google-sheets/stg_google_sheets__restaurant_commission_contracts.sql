with source as (

    select * from {{ source('google_sheets', 'restaurant_commission_contracts') }}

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
        contract_id,
        restaurant_id,
        trim(restaurant_name) as restaurant_name,
        cast(commission_pct as number(18, 6)) as commission_pct,
        cast(onboarding_fee as number(18, 2)) as onboarding_fee,
        cast(effective_from as date) as effective_from,
        cast(effective_to as date) as effective_to,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
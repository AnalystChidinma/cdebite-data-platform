with source as (

    select * from {{ source('google_sheets', 'marketing_campaigns_promos') }}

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
        campaign_promo_id,
        trim(campaign_name) as campaign_name,
        nullif(upper(trim(promo_code)), '') as promo_code,
        lower(trim(discount_type)) as discount_type,
        discount_value,
        min_order_subtotal,
        cast(start_date as date) as start_date,
        cast(end_date as date) as end_date,
        trim(target_city) as target_city,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
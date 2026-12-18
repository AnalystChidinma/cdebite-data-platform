with source as (

    select * from {{ source('postgres', 'orders') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by order_id
        order by updated_at desc, _ingested_at desc, _source_file desc
    ) = 1

),

renamed as (

    select
        order_id,
        user_id,
        restaurant_id,
        courier_id,
        delivery_latitude,
        delivery_longitude,
        nullif(upper(trim(promo_code)), '') as promo_code,
        lower(trim(order_status)) as order_status,
        subtotal_amount,
        delivery_fee,
        discount_amount,
        total_amount,
        placed_at,
        preparing_at,
        picked_up_at,
        delivered_at,
        cancelled_at,
        updated_at,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
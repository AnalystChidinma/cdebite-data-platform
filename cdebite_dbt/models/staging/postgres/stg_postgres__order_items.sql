with source as (

    select * from {{ source('postgres', 'order_items') }}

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
        order_item_id,
        order_id,
        trim(item_name) as item_name,
        lower(trim(item_category)) as item_category,
        quantity,
        unit_price,
        line_total,
        created_at,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
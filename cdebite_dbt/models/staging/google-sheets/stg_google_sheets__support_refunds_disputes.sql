with source as (

    select * from {{ source('google_sheets', 'support_refunds_disputes') }}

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
        ticket_id,
        order_id,
        trim(reason) as reason,
        cast(refund_amount as number(18, 2)) as refund_amount,
        lower(trim(status)) as status,
        created_at,
        _ingested_at,
        _source_file

    from latest_snapshot

)

select * from renamed
with source as (

    select * from {{ source('postgres', 'payments') }}

),

deduplicated as (

    select *
    from source

    qualify row_number() over (
        partition by payment_id
        order by updated_at desc, _ingested_at desc, _source_file desc
    ) = 1

),

renamed as (

    select
        payment_id,
        order_id,
        lower(trim(payment_method)) as payment_method,
        lower(trim(payment_status)) as payment_status,
        amount,
        upper(trim(currency)) as currency,
        provider_txn_ref,
        attempt_number,
        created_at,
        updated_at,
        _ingested_at,
        _source_file

    from deduplicated

)

select * from renamed
with orders as (

    select * from {{ ref('stg_postgres__orders') }}

),

contracts as (

    select *
    from {{ ref('stg_google_sheets__restaurant_commission_contracts') }}

),

joined as (

    select
        orders.order_id,
        orders.restaurant_id,
        orders.placed_at,
        orders.order_status,
        orders.subtotal_amount,

        contracts.contract_id,
        contracts.commission_pct,
        contracts.effective_from,
        contracts.effective_to

    from orders

    left join contracts
        on orders.restaurant_id = contracts.restaurant_id
        and cast(
            convert_timezone('Europe/Lisbon', orders.placed_at)
            as date
        ) between contracts.effective_from
              and contracts.effective_to

),

calculated as (

    select
        *,

        round(
            subtotal_amount * commission_pct / 100,
            2
        ) as commission_amount,

        case
            when contract_id is null then false
            else true
        end as has_matching_contract

    from joined

)

select * from calculated
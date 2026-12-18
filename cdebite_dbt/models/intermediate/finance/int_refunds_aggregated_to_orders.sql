with refunds as (

    select *
    from {{ ref('stg_google_sheets__support_refunds_disputes') }}

),

aggregated as (

    select
        order_id,

        count(*) as support_ticket_count,

        count(
            case when status = 'approved'
                then 1 end
        ) as approved_refund_count,

        count(
            case when status = 'pending'
                then 1 end
        ) as pending_refund_count,

        sum(
            case when status = 'approved'
                then refund_amount
                else 0
            end
        ) as approved_refund_amount,

        sum(
            case when status = 'pending'
                then refund_amount
                else 0
            end
        ) as pending_refund_amount

    from refunds

    group by order_id

)

select * from aggregated
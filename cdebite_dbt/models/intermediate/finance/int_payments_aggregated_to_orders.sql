with payments as (

    select * from {{ ref('stg_postgres__payments') }}

),

aggregated as (

    select
        order_id,
        currency,

        count(*) as payment_attempt_count,

        count(
            case when payment_status = 'succeeded'
                then 1 end
        ) as successful_payment_count,

        count(
            case when payment_status = 'failed'
                then 1 end
        ) as failed_payment_count,

        greatest(count(*) - 1, 0) as payment_retry_count,

        sum(
            case when payment_status = 'succeeded'
                then amount
                else 0
            end
        ) as successful_payment_amount,

        sum(
            case when payment_status = 'failed'
                then amount
                else 0
            end
        ) as failed_payment_amount,

        min(created_at) as first_payment_at,

        max(created_at) as last_payment_at

    from payments

    group by order_id, currency

)

select * from aggregated
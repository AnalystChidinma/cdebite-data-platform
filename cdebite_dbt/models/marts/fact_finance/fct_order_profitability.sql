with orders as (

    select *
    from {{ ref('stg_postgres__orders') }}

),

payments as (

    select *
    from {{ ref('int_payments_aggregated_to_orders') }}

),

refunds as (

    select *
    from {{ ref('int_refunds_aggregated_to_orders') }}

),

commissions as (

    select *
    from {{ ref('int_orders_with_commissions') }}

),

courier_costs as (

    select *
    from {{ ref('int_orders_with_courier_costs') }}

),

promotions as (

    select *
    from {{ ref('dim_promotions') }}

),

joined as (

    select
        orders.order_id,
        orders.user_id,
        orders.restaurant_id,
        orders.courier_id,
        promotions.campaign_promo_id,
        orders.promo_code,
        orders.order_status,
        orders.placed_at,

        cast(
            convert_timezone('Europe/Lisbon', orders.placed_at)
            as date
        ) as order_date,

        orders.subtotal_amount,
        orders.delivery_fee,
        orders.discount_amount,
        orders.total_amount,

        payments.currency,

        coalesce(payments.payment_attempt_count, 0)
            as payment_attempt_count,

        coalesce(payments.successful_payment_count, 0)
            as successful_payment_count,

        coalesce(payments.failed_payment_count, 0)
            as failed_payment_count,

        coalesce(payments.payment_retry_count, 0)
            as payment_retry_count,

        coalesce(payments.successful_payment_amount, 0)
            as successful_payment_amount,

        coalesce(payments.failed_payment_amount, 0)
            as failed_payment_amount,

        coalesce(refunds.support_ticket_count, 0)
            as support_ticket_count,

        coalesce(refunds.approved_refund_count, 0)
            as approved_refund_count,

        coalesce(refunds.pending_refund_count, 0)
            as pending_refund_count,

        coalesce(refunds.approved_refund_amount, 0)
            as approved_refund_amount,

        coalesce(refunds.pending_refund_amount, 0)
            as pending_refund_amount,

        commissions.contract_id,
        commissions.commission_pct,
        commissions.commission_amount,

        coalesce(commissions.has_matching_contract, false)
            as has_matching_contract,

        courier_costs.shift_id,
        courier_costs.allocated_labour_cost,
        courier_costs.shift_coverage_status,

        coalesce(courier_costs.has_allocated_labour_cost, false)
            as has_allocated_labour_cost

    from orders

    left join payments
        on orders.order_id = payments.order_id

    left join refunds
        on orders.order_id = refunds.order_id

    left join commissions
        on orders.order_id = commissions.order_id

    left join courier_costs
        on orders.order_id = courier_costs.order_id

    left join promotions
        on orders.promo_code = promotions.promo_code
        and cast(
            convert_timezone('Europe/Lisbon', orders.placed_at)
            as date
        ) between promotions.start_date
            and promotions.end_date

),

calculated as (

    select
        *,

        subtotal_amount + delivery_fee - discount_amount
            as expected_order_amount,

        total_amount - successful_payment_amount
            as payment_collection_difference,

        successful_payment_amount - approved_refund_amount
            as collections_less_approved_refunds,

        case
            when order_status = 'delivered'
                and has_matching_contract
            then commission_amount + delivery_fee
        end as estimated_platform_revenue

    from joined

),

contribution as (

    select
        *,

        estimated_platform_revenue
            - discount_amount
            - approved_refund_amount
            as contribution_before_labour

    from calculated

),

final as (

    select
        *,

        case
            when order_status = 'delivered'
                and has_matching_contract
                and has_allocated_labour_cost
            then round(
                contribution_before_labour
                    - allocated_labour_cost,
                2
            )
        end as estimated_contribution_margin,

        case
            when order_status != 'delivered'
                then 'not_delivered'

            when not has_matching_contract
                then 'missing_commission_contract'

            when not has_allocated_labour_cost
                then 'missing_courier_cost'

            else 'estimate_available'

        end as profitability_status

    from contribution

)

select * from final
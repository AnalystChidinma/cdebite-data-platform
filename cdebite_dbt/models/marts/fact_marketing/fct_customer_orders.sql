with orders as (

    select *
    from {{ ref('stg_postgres__orders') }}

),

promotions as (

    select *
    from {{ ref('dim_promotions') }}

),

delivered_orders as (

    select
        order_id,
        user_id,
        placed_at,
        promo_code,

        row_number() over (
            partition by user_id
            order by placed_at, order_id
        ) as customer_order_number,

        count(*) over (
            partition by user_id
        ) as customer_total_delivered_orders,

        lag(placed_at) over (
            partition by user_id
            order by placed_at, order_id
        ) as previous_order_at,

        lead(placed_at) over (
            partition by user_id
            order by placed_at, order_id
        ) as next_order_at,

        lead(promo_code) over (
            partition by user_id
            order by placed_at, order_id
        ) as next_order_promo_code

    from orders

    where order_status = 'delivered'

),

joined as (

    select
        orders.order_id,
        orders.user_id,
        orders.restaurant_id,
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

        delivered_orders.customer_order_number,
        delivered_orders.customer_total_delivered_orders,
        delivered_orders.previous_order_at,
        delivered_orders.next_order_at,
        delivered_orders.next_order_promo_code

    from orders

    left join delivered_orders
        on orders.order_id = delivered_orders.order_id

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

        datediff(
            second,
            previous_order_at,
            placed_at
        ) / 86400.0 as days_since_previous_order,

        datediff(
            second,
            placed_at,
            next_order_at
        ) / 86400.0 as days_until_next_order,

        case
            when order_status = 'delivered' then true
            else false
        end as is_delivered,

        case
            when promo_code is not null then true
            else false
        end as is_promotional_order,

        case
            when customer_order_number = 1 then true
            else false
        end as is_first_order,

        case
            when customer_order_number > 1 then true
            else false
        end as is_repeat_order,

        case
            when next_order_at is not null then true
            else false
        end as has_subsequent_order,

        case
            when next_order_at is not null
                and next_order_promo_code is null
            then true
            else false
        end as next_order_without_promotion

    from joined

),

final as (

    select
        *,

        case
            when not is_delivered
                then 'not_delivered'

            when customer_total_delivered_orders = 1
                then 'one_time_customer'

            else 'repeat_customer'

        end as customer_purchase_status,

        case
            when not is_promotional_order
                then 'no_promotion'

            when campaign_promo_id is null
                then 'unmatched_campaign'

            else 'matched_campaign'

        end as promotion_attribution_status

    from calculated

)

select * from final
with promotions as (

    select *
    from {{ ref('stg_google_sheets__marketing_campaigns_promos') }}

),

final as (

    select
        campaign_promo_id,
        campaign_name,
        promo_code,
        discount_type,
        discount_value,
        min_order_subtotal,
        start_date,
        end_date,
        target_city

    from promotions

)

select * from final
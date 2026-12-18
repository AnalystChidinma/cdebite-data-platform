select
    campaign_promo_id,
    promo_code,
    start_date,
    end_date

from {{ ref('dim_promotions') }}

where start_date > end_date
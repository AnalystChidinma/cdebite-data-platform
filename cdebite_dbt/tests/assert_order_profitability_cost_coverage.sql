select
    order_id,
    profitability_status,
    allocated_labour_cost,
    estimated_contribution_margin

from {{ ref('fct_order_profitability') }}

where estimated_contribution_margin is not null

    and (
        profitability_status != 'estimate_available'
        or allocated_labour_cost is null
    )
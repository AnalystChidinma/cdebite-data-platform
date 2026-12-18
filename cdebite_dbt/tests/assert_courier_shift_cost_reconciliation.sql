select
    shift_id,
    shift_hours,
    shift_labour_cost,
    allocated_labour_cost,
    unallocated_labour_cost

from {{ ref('fct_courier_shifts') }}

where abs(
        shift_labour_cost
        - allocated_labour_cost
        - unallocated_labour_cost
    ) > 0.01

    or shift_hours <= 0

    or allocated_labour_cost < 0

    or unallocated_labour_cost < -0.01
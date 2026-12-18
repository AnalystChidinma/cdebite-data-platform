with couriers as (

    select *
    from {{ ref('stg_postgres__couriers') }}

),

final as (

    select
        courier_id,
        full_name as courier_name,
        city,
        vehicle_type,
        created_at

    from couriers

)

select * from final
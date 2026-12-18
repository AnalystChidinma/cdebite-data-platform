with customers as (

    select *
    from {{ ref('stg_postgres__users') }}

),

final as (

    select
        user_id,
        city,
        account_status,
        signup_at,
        updated_at

    from customers

)

select * from final
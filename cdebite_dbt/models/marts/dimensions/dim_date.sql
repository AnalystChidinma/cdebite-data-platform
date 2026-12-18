with date_spine as (

    select
        dateadd(
            day,
            row_number() over (order by seq4()) - 1,
            '2026-01-01'::date
        ) as date_day

    from table(generator(rowcount => 1826))

),

final as (

    select
        date_day,

        year(date_day) as year_number,

        quarter(date_day) as quarter_number,

        month(date_day) as month_number,

        monthname(date_day) as month_name,

        weekiso(date_day) as week_number,

        yearofweekiso(date_day) as week_year,

        day(date_day) as day_of_month,

        dayofweekiso(date_day) as day_of_week,

        dayname(date_day) as day_name,

        date_trunc('month', date_day) as month_start_date,

        last_day(date_day) as month_end_date,

        to_char(date_day, 'YYYY-MM') as year_month,

        dayofweekiso(date_day) in (6, 7) as is_weekend

    from date_spine

)

select * from final
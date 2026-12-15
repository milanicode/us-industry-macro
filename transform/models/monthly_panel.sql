-- Monthly mart. Each industry-month keeps the excess return and all ten moves.
-- Only months where all ten moves exist are kept. That is the study window.
-- The statistics are calculated from this mart.

with pivoted as (
    select
        month_end_date,
        max(case when driver_id = 'oil' then monthly_move end) as oil_move,
        max(case when driver_id = 'copper' then monthly_move end) as copper_move,
        max(case when driver_id = 'fear' then monthly_move end) as fear_move,
        max(case when driver_id = 'long_rate' then monthly_move end) as long_rate_move,
        max(case when driver_id = 'short_rate' then monthly_move end) as short_rate_move,
        max(case when driver_id = 'dollar' then monthly_move end) as dollar_move,
        max(case when driver_id = 'gold' then monthly_move end) as gold_move,
        max(case when driver_id = 'credit' then monthly_move end) as credit_move,
        max(case when driver_id = 'unemployment' then monthly_move end) as unemployment_move,
        max(case when driver_id = 'inflation' then monthly_move end) as inflation_move,
        count(monthly_move) as move_count
    from {{ ref('driver_month') }}
    group by month_end_date
)

select
    month.month_end_date,
    month.year,
    month.quarter,
    month.recession,
    month.after_2022_hikes,
    industry.industry_code,
    industry.industry_name,
    industry_return.total_return,
    industry_return.treasury_bill,
    industry_return.excess_return,
    pivoted.oil_move,
    pivoted.copper_move,
    pivoted.fear_move,
    pivoted.long_rate_move,
    pivoted.short_rate_move,
    pivoted.dollar_move,
    pivoted.gold_move,
    pivoted.credit_move,
    pivoted.unemployment_move,
    pivoted.inflation_move
from {{ ref('industry_return') }} as industry_return
inner join {{ ref('month') }} as month
    on industry_return.month_end_date = month.month_end_date
inner join {{ ref('industry') }} as industry
    on industry_return.industry_code = industry.industry_code
inner join pivoted
    on industry_return.month_end_date = pivoted.month_end_date
where pivoted.move_count = 10
  and pivoted.oil_move is not null
  and pivoted.copper_move is not null
  and pivoted.fear_move is not null
  and pivoted.long_rate_move is not null
  and pivoted.short_rate_move is not null
  and pivoted.dollar_move is not null
  and pivoted.gold_move is not null
  and pivoted.credit_move is not null
  and pivoted.unemployment_move is not null
  and pivoted.inflation_move is not null

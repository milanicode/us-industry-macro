-- Fails when any industry-month is repeated on the finished monthly table.
select
    month_end_date,
    industry_code,
    count(*) as row_count
from {{ ref('monthly_panel') }}
group by month_end_date, industry_code
having count(*) > 1

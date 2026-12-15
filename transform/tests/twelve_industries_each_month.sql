-- Fails when a study-window month is missing one of the twelve industries.
select
    month_end_date,
    count(distinct industry_code) as industry_count
from {{ ref('monthly_panel') }}
group by month_end_date
having count(distinct industry_code) <> 12

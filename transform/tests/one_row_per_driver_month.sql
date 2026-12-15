-- Fails when a driver-month is repeated.
select
    month_end_date,
    driver_id,
    count(*) as row_count
from {{ ref('driver_month') }}
group by month_end_date, driver_id
having count(*) > 1

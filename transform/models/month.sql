-- One row is one month.
-- Recession is a yes or no label. It is not a driver and not a monthly move.
-- after_2022_hikes is yes when the month ends on or after 31 March 2022.

with fred_months as (
    select distinct date_trunc('month', obs_date)::date as month_start
    from {{ source('raw', 'fred_observation') }}
),

french_months as (
    select distinct make_date(month_yyyymm // 100, month_yyyymm % 100, 1) as month_start
    from {{ source('raw', 'french_industry_return') }}
    where total_return_percent > -99
),

spine as (
    select month_start from fred_months
    union
    select month_start from french_months
),

recession_flag as (
    select
        date_trunc('month', obs_date)::date as month_start,
        max(value) = 1 as recession
    from {{ source('raw', 'fred_observation') }}
    where series_id = 'USREC'
      and value is not null
    group by 1
)

select
    last_day(spine.month_start) as month_end_date,
    year(spine.month_start) as year,
    quarter(spine.month_start) as quarter,
    coalesce(recession_flag.recession, false) as recession,
    last_day(spine.month_start) >= date '2022-03-31' as after_2022_hikes
from spine
left join recession_flag
    on spine.month_start = recession_flag.month_start

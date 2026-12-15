-- Industry-month fact. French files arrive in percent. This table stores decimals.
-- The markers -99.99 and -999 mean missing, and those rows are dropped.
-- Excess return is the industry gain minus the Treasury bill.

with industry_gain as (
    select
        make_date(month_yyyymm // 100, month_yyyymm % 100, 1) as month_start,
        industry_code,
        total_return_percent
    from {{ source('raw', 'french_industry_return') }}
    where total_return_percent > -99
),

treasury_bill as (
    select
        make_date(month_yyyymm // 100, month_yyyymm % 100, 1) as month_start,
        treasury_bill_percent
    from {{ source('raw', 'french_treasury_bill') }}
    where treasury_bill_percent > -99
)

select
    last_day(industry_gain.month_start) as month_end_date,
    industry_gain.industry_code,
    industry_gain.total_return_percent / 100.0 as total_return,
    treasury_bill.treasury_bill_percent / 100.0 as treasury_bill,
    (industry_gain.total_return_percent - treasury_bill.treasury_bill_percent) / 100.0 as excess_return
from industry_gain
inner join treasury_bill
    on industry_gain.month_start = treasury_bill.month_start

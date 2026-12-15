-- A few Energy months from the monthly mart.
select
    month_end_date, -- The last calendar day of the month.
    industry_name, -- The plain name. Energy is the group that sells oil and related fuel.
    recession, -- Yes or no. A label for the month, not a driver and not a monthly move.
    total_return, -- The industry gain that month, including dividends, in decimals.
    treasury_bill, -- The gain on a one-month Treasury bill, in decimals.
    excess_return, -- Excess return: the industry gain minus the Treasury bill, in decimals.
    oil_move, -- Percent change from the last oil price in the previous month to the last oil price in this month. 0.08 means an 8 percent rise.
    copper_move, -- Percent change in the copper price.
    fear_move, -- Change in the VIX, in index points.
    long_rate_move, -- Change in the 10-year yield, in percentage points. A move from 4.0 to 4.2 is 0.2.
    short_rate_move, -- Change in the 2-year yield, in percentage points.
    dollar_move, -- Percent change in the broad dollar index.
    gold_move, -- Percent change in the gold price index, not a dollar-per-ounce move.
    credit_move, -- Change in the corporate borrowing premium, in percentage points.
    unemployment_move, -- Change in the unemployment rate, in percentage points.
    inflation_move -- Percent change in the consumer price index that month.
from monthly_panel
where industry_code = 'Enrgy'
order by month_end_date desc
limit 8;

-- One correlation in SQL, so a guest can see that the website number comes from the table.
select
    corr(excess_return, oil_move) as oil_energy_correlation -- Correlation of Energy's excess return with the oil move, over every complete month.
from monthly_panel
where industry_code = 'Enrgy';

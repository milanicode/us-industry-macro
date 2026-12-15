-- One downloaded FRED series. Ten rows are drivers. USREC is a month label only.
-- series_choice records the id that actually downloaded. A note means a substitute.

with defined as (
select
    series_id,
    plain_name,
    source,
    units,
    what_it_is,
    why_it_matters,
    move_meaning,
    is_driver,
    driver_id,
    move_kind,
    level_rule,
    raw_unit_label,
    sort_order
from (
    values
    (
        'DCOILWTICO',
        'Oil',
        'FRED',
        'Dollars per barrel',
        'The price of US crude oil, West Texas Intermediate.',
        'Energy firms sell oil. Many other firms buy fuel. The same price jump is different news for each group.',
        'Percent change from the last price in the previous month to the last price in this month. A result of 0.08 is an 8 percent rise.',
        true,
        'oil',
        'percent',
        'month_end',
        'A 1.0 move is a doubling of the month-end oil price.',
        1
    ),
    (
        'PCOPPUSDM',
        'Copper',
        'FRED',
        'Dollars per metric ton',
        'The world price of copper.',
        'Copper goes into buildings, wires, and electronics. A rising price often shows up when factories are busy.',
        'Percent change. A result of 0.08 is an 8 percent rise.',
        true,
        'copper',
        'percent',
        'monthly',
        'A 1.0 move is a doubling of the copper price.',
        2
    ),
    (
        'VIXCLS',
        'Market fear',
        'FRED',
        'Index points',
        'The VIX. A traded gauge of how much investors will pay to protect themselves against a drop in US stocks over the next month. People call it the fear gauge.',
        'When fear jumps, many stock groups fall together. Some fall more than others.',
        'Change in index points. A move from 18 to 21 is +3.',
        true,
        'fear',
        'difference',
        'month_end',
        'A 1.0 move is a 1 point rise in the VIX.',
        3
    ),
    (
        'DGS10',
        'Long-term rate',
        'FRED',
        'Percent per year',
        'The 10-year yield. The interest rate the US government pays to borrow for ten years.',
        'A higher long-term rate is a higher hurdle for businesses whose payoff is far in the future. Utilities are often compared with this rate, because a buyer could lend to the government instead.',
        'Change in percentage points. A move from 4.0 to 4.2 is +0.2.',
        true,
        'long_rate',
        'difference',
        'month_end',
        'A 1.0 move is a 1 percentage-point rise in the 10-year yield.',
        4
    ),
    (
        'DGS2',
        'Short-term rate',
        'FRED',
        'Percent per year',
        'The 2-year yield. The interest rate the US government pays to borrow for two years. It moves when investors change their guess about Federal Reserve policy over the next couple of years.',
        'Banks and other lenders care about short-term borrowing costs. The yield also moves many stocks because it signals near-term policy.',
        'Change in percentage points, the same units as the 10-year. A move from 4.0 to 4.2 is +0.2.',
        true,
        'short_rate',
        'difference',
        'month_end',
        'A 1.0 move is a 1 percentage-point rise in the 2-year yield.',
        5
    ),
    (
        'DTWEXBGS',
        'Dollar',
        'FRED',
        'Index level',
        'The broad dollar index. How many foreign currencies one dollar buys, on average, as published by the Federal Reserve. The index starts in 2006.',
        'A stronger dollar can squeeze US firms that sell abroad. Oil is priced in dollars, so the dollar and oil often move in the same months.',
        'Percent change. A result of 0.02 is a 2 percent rise in the index.',
        true,
        'dollar',
        'percent',
        'month_end',
        'A 1.0 move is a doubling of the dollar index.',
        6
    ),
    (
        'IQ12260',
        'Gold',
        'FRED',
        'Price index, not dollars per ounce',
        'The export price index for nonmonetary gold. An official price index, not a quote in dollars per ounce. History starts in December 1984.',
        'Gold is where some investors go when they want a holding other than stocks or dollars. A rise in the index often arrives in the same months as fear or a weaker dollar, so those forces can share the credit.',
        'Percent change in the monthly index. A result of 0.08 means the index rose 8 percent, not that an ounce rose by 8 dollars.',
        true,
        'gold',
        'percent',
        'monthly',
        'A 1.0 move is a doubling of the gold price index.',
        7
    ),
    (
        'BAA10Y',
        'Corporate borrowing premium',
        'FRED',
        'Percentage points over the 10-year yield',
        'The extra yield, in percentage points, that a medium-quality company pays to borrow, over what the US government pays for ten years. History starts in January 1986.',
        'When this gap widens, borrowing costs more than lending to the government. Finance and cyclical industries feel that stress. Utilities, which borrow more steadily, feel it less.',
        'Change in percentage points. A move from 2.0 to 2.3 is +0.3.',
        true,
        'credit',
        'difference',
        'month_end',
        'A 1.0 move is a 1 percentage-point rise in the extra yield.',
        8
    ),
    (
        'UNRATE',
        'Unemployment',
        'FRED',
        'Percent of the labor force',
        'The unemployment rate. The share of the labor force without a job. It is published for the month, like the consumer price index.',
        'Shops, everyday consumer goods, and finance care about jobs. When more people are out of work, household spending and loan payments come under pressure.',
        'Change in percentage points. A move from 4.0 to 4.2 is +0.2.',
        true,
        'unemployment',
        'difference',
        'monthly',
        'A 1.0 move is a 1 percentage-point rise in the unemployment rate.',
        9
    ),
    (
        'CPIAUCSL',
        'Inflation',
        'FRED',
        'Index level',
        'The Consumer Price Index. The level of prices paid by a typical US household.',
        'Faster inflation changes costs. It also changes how investors read interest rates.',
        'Percent change in the index that month. A result of 0.003 is a 0.3 percent rise in prices.',
        true,
        'inflation',
        'percent',
        'monthly',
        'A 1.0 move is a doubling of the consumer price index.',
        10
    ),
    (
        'USREC',
        'Recession label',
        'FRED',
        'Yes or no',
        'Months the US economy was in a recession, using dates from the National Bureau of Economic Research.',
        'It is a label on the month so a guest can see which months were later called recessions. It is not a force the study compares with industries.',
        'Not a monthly move. The dates are assigned after the fact, so the flag was not a number anyone could see at the time.',
        false,
        null,
        null,
        'monthly',
        null,
        null
    )
) as series (
    series_id,
    plain_name,
    source,
    units,
    what_it_is,
    why_it_matters,
    move_meaning,
    is_driver,
    driver_id,
    move_kind,
    level_rule,
    raw_unit_label,
    sort_order
)
),

choice as (
    select
        series_role,
        series_id,
        note
    from {{ source('raw', 'series_choice') }}
)

select
    coalesce(choice.series_id, defined.series_id) as series_id,
    defined.plain_name,
    defined.source,
    defined.units,
    defined.what_it_is,
    defined.why_it_matters,
    defined.move_meaning,
    defined.is_driver,
    defined.driver_id,
    defined.move_kind,
    defined.level_rule,
    defined.raw_unit_label,
    defined.sort_order,
    choice.note as selection_note
from defined
left join choice
    on choice.series_role = case
        when defined.is_driver then defined.driver_id
        else 'recession'
    end

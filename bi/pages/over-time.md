---
title: Over time
sidebar_position: 4
---

A rolling correlation uses the last 36 months at each point. It shows whether an industry and a driver still moved together after the relationship had time to change. There is no rolling regression. Three years is enough to watch a correlation move, and it is too short to split ten drivers cleanly.

```sql industries
select distinct industry_code, industry_name
from study.rolling_correlation
order by industry_name
```

```sql drivers
select distinct driver_id, driver_name, sort_order
from study.rolling_correlation
order by sort_order
```

<Dropdown
  data={industries}
  name=industry
  value=industry_code
  label=industry_name
  defaultValue="Enrgy"
  title="Industry"
/>

<Dropdown
  data={drivers}
  name=driver
  value=driver_id
  label=driver_name
  defaultValue="oil"
  title="Driver"
/>

```sql latest
select
    printf(
        'The 36-month correlation is %.2f as of %s.',
        correlation,
        strftime(month_end_date, '%B %Y')
    ) as sentence
from study.rolling_correlation
where industry_code = '${inputs.industry.value}'
  and driver_id = '${inputs.driver.value}'
order by month_end_date desc
limit 1
```

## <Value data={latest} column=sentence />

```sql rolling
select month_end_date, correlation
from study.rolling_correlation
where industry_code = '${inputs.industry.value}'
  and driver_id = '${inputs.driver.value}'
order by month_end_date
```

```sql recessions
select start_date, end_date
from study.recession_span
order by start_date
```

<LineChart
  data={rolling}
  x=month_end_date
  y=correlation
  yMin={-1}
  yMax={1}
  yFmt=num2
  lineColor="#0072B2"
  xAxisTitle="Month"
  title="Rolling correlation, with recessions shaded"
>
  <ReferenceArea
    data={recessions}
    xMin=start_date
    xMax=end_date
    color="#c8c8c8"
    opacity={0.55}
    label="Recession"
  />
</LineChart>

```sql extreme
with moves as (
    select distinct month_end_date, 'oil' as driver_id, oil_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'copper' as driver_id, copper_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'fear' as driver_id, fear_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'long_rate' as driver_id, long_rate_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'short_rate' as driver_id, short_rate_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'dollar' as driver_id, dollar_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'gold' as driver_id, gold_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'credit' as driver_id, credit_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'unemployment' as driver_id, unemployment_move as move from study.monthly_panel
    union all
    select distinct month_end_date, 'inflation' as driver_id, inflation_move as move from study.monthly_panel
),
chosen as (
    select moves.month_end_date, named.driver_name
    from moves
    inner join (
        select distinct driver_id, driver_name
        from study.rolling_correlation
    ) as named
        on named.driver_id = moves.driver_id
    where moves.driver_id = '${inputs.driver.value}'
      and moves.move is not null
    order by abs(moves.move) desc, moves.month_end_date
    limit 1
)
select printf(
    'A single extreme month can move this 36-month correlation when it enters the window and again when it leaves, 36 months later. For %s, the largest absolute monthly move in the study is %s.',
    driver_name,
    strftime(month_end_date, '%B %Y')
) as sentence
from chosen
```

<Value data={extreme} column=sentence />

Each point is the correlation of that industry's excess return with the chosen driver over the previous 36 months. The vertical axis has no units and runs from −1 to +1. Grey bands are months the National Bureau of Economic Research later marked as recessions, using the FRED series USREC. Those dates are a label, not an eleventh driver. The chart describes the months we have. It is not a forecast of the next point.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

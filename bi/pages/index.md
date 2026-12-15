---
title: Overview
sidebar_position: 1
---

When oil, copper, gold, market fear, the 2-year yield, the 10-year yield, the corporate borrowing premium, the dollar, unemployment, or inflation moves in a month, which of twelve US industries move with it?

The outcome is the excess return, the industry's monthly gain minus the gain on a one-month Treasury bill. A correlation is a number from −1 to +1 that says whether the excess return and one driver usually rose in the same months. A coefficient, also called a beta, is the ordinary least squares (OLS) slope from a regression on all ten monthly moves together. The pages scale that slope to a one-standard-deviation move and express it in percentage points of monthly excess return. Intervals on the later pages use Newey-West heteroskedasticity and autocorrelation consistent (HAC) standard errors. These numbers are a description of the months in the study. They are not a forecast, and they are not a trading signal.

```sql study_window
select title as sentence
from study.chart_copy
where chart_id = 'study_window'
  and window_id = 'all_years'
```

<Value data={study_window} column=sentence />

```sql findings
select sort_order, label, sentence
from study.finding
order by sort_order
```

{#each findings as finding}

### {finding.label}

{finding.sentence}

{/each}

## How the industries move with the drivers

The grid below is the all-years correlation of each industry's excess return with each driver's monthly move. Blue and orange are opposite signs, and the scale is centered on zero.

```sql heatmap
select
    industry_name,
    driver_name,
    correlation,
    sort_order,
    case industry_code
        when 'NoDur' then 1
        when 'Durbl' then 2
        when 'Manuf' then 3
        when 'Enrgy' then 4
        when 'Chems' then 5
        when 'BusEq' then 6
        when 'Telcm' then 7
        when 'Utils' then 8
        when 'Shops' then 9
        when 'Hlth' then 10
        when 'Money' then 11
        else 12
    end as industry_sort
from study.pair_correlation
where window_id = 'all_years'
```

<Heatmap
  data={heatmap}
  x=driver_name
  y=industry_name
  value=correlation
  valueFmt=num2
  min={-1}
  max={1}
  colorScale={['#0072B2', '#f7f7f7', '#E69F00']}
  xSort=sort_order
  ySort=industry_sort
  nullsZero={false}
  chartAreaHeight={520}
  cellHeight={28}
  xLabelRotation={40}
  leftPadding={8}
/>

Each cell is the correlation, from −1 to +1, between that industry's monthly excess return and that driver's monthly move over every complete month in the study.

The [heatmap](/heatmap) adds the months since March 2022. [Controlled effects](/effects) shows one industry's regression. [Over time](/over-time) follows a 36-month rolling correlation. [Drivers vs drivers](/drivers) shows how the ten drivers move with each other. The [method](/method) records the definitions and the release-month check.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

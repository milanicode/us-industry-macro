---
title: Heatmap
sidebar_position: 2
---

This page answers which industries and which drivers rose in the same months, and which moved apart.

A correlation runs from −1 to +1 and has no units. All years uses every complete month. Since March 2022 uses the same ten drivers from the month the Federal Reserve began that hiking cycle, and that window is short.

<ButtonGroup name=window title="Window" defaultValue="all_years">
  <ButtonGroupItem valueLabel="All years" value="all_years" defaultValue="all_years" />
  <ButtonGroupItem valueLabel="Since March 2022" value="since_2022_hikes" />
</ButtonGroup>

```sql copy
select title, caption
from study.chart_copy
where chart_id = 'heatmap'
  and window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
```

```sql window_meta
select max(n_months) as n_months
from study.regression_fit
where window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
```

{#if inputs.window === 'since_2022_hikes'}

These estimates use the months since March 2022 only. With <Value data={window_meta} column=n_months /> months, the estimates are rough and the intervals are wide.

{/if}

## <Value data={copy} column=title />

How to read this: blue and orange are opposite directions, and the scale is centered on zero.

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
where window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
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

<Value data={copy} column=caption />

The vertical axis lists the twelve industries, and the horizontal axis lists the ten drivers. Each number is a correlation over <Value data={window_meta} column=n_months /> months.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

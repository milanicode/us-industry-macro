---
title: Drivers vs drivers
sidebar_position: 5
---

This page answers whether the ten drivers move with each other, which is why a one-driver correlation can give two forces credit for one shared move.

When two drivers rise in the same months, the ordinary least squares coefficient on each one is less cleanly separated. A variance inflation factor (VIF) near 1 means the driver is not predictable from the other nine.

A VIF above about 5 is the level at which that split becomes a problem. A value below 5, including a value near 3, is not treated as one.

<ButtonGroup name=window title="Window" defaultValue="all_years">
  <ButtonGroupItem valueLabel="All years" value="all_years" defaultValue="all_years" />
  <ButtonGroupItem valueLabel="Since March 2022" value="since_2022_hikes" />
</ButtonGroup>

```sql copy
select title, caption
from study.chart_copy
where chart_id = 'drivers'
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

How to read this: a cell near 1 means those two drivers rose together, and the diagonal is 1 because a driver matches itself.

```sql matrix
select
    driver_a_name,
    driver_b_name,
    correlation,
    sort_a,
    sort_b
from study.driver_correlation
where window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
```

<Heatmap
  data={matrix}
  x=driver_b_name
  y=driver_a_name
  value=correlation
  valueFmt=num2
  min={-1}
  max={1}
  colorScale={['#0072B2', '#f7f7f7', '#E69F00']}
  xSort=sort_b
  ySort=sort_a
  nullsZero={false}
  chartAreaHeight={480}
  cellHeight={32}
  xLabelRotation={40}
/>

```sql vif
select driver_name, vif, sort_order
from study.driver_vif
where window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
order by sort_order
```

<BarChart
  data={vif}
  x=driver_name
  y=vif
  yFmt=num1
  swapXY=true
  sort=false
  fillColor="#0072B2"
  xAxisTitle="Driver"
  yAxisTitle="VIF"
  title="Variance inflation factors for the ten drivers"
  chartAreaHeight={420}
/>

<Value data={copy} column=caption />

These correlations and variance inflation factors use <Value data={window_meta} column=n_months /> months. Correlated drivers are why a simple correlation and a coefficient can disagree, including in sign.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

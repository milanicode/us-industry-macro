---
title: Overview
sidebar_position: 1
---

This page shows which of twelve US industries have moved with oil, interest rates, the dollar, credit, and market fear, and why a business would care. The measure is the excess return, the monthly gain over a one-month Treasury bill, and the [method](/method) page records how each number is built.

```sql study_window
select title as sentence
from study.chart_copy
where chart_id = 'study_window'
  and window_id = 'all_years'
```

<Value data={study_window} column=sentence />

```sql findings
select finding_id, sort_order, label, sentence
from study.finding
order by sort_order
```

{#each findings as finding}

### {finding.label}

**What the data shows.** {finding.sentence.split("||")[0].trim()}

**What it means for a business.** {finding.sentence.split("||")[1].trim()}

{#if finding.finding_id === 'oil'}

See it on the [heatmap](/heatmap) and on [controlled effects](/effects).

{/if}

{#if finding.finding_id === 'fear'}

See it on the [heatmap](/heatmap).

{/if}

{#if finding.finding_id === 'rates'}

See it on [controlled effects](/effects).

{/if}

{#if finding.finding_id === 'dollar'}

See it on the [heatmap](/heatmap).

{/if}

{#if finding.finding_id === 'credit'}

See it on [controlled effects](/effects).

{/if}

{#if finding.finding_id === 'vif'}

See it on [drivers versus drivers](/drivers).

{/if}

{/each}

## How the industries move with the drivers

```sql heatmap_copy
select title
from study.chart_copy
where chart_id = 'heatmap'
  and window_id = 'all_years'
```

<Value data={heatmap_copy} column=title />

How to read this: blue means the industry and the driver rose in the same months, orange means they moved in opposite directions, and the scale is centered on zero.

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

The [heatmap](/heatmap) adds the months since March 2022, and [controlled effects](/effects) holds the other drivers fixed for one industry. [Over time](/over-time) follows a 36-month rolling correlation, [drivers versus drivers](/drivers) shows how the ten forces move with each other, and the [method](/method) records the definitions.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

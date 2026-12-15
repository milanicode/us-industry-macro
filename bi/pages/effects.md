---
title: Controlled effects
sidebar_position: 3
---

This page answers how large each driver's link is for one industry, once the other nine are held fixed.

Each industry has one regression of its excess return on all ten monthly moves (ordinary least squares, or OLS). The dot is the coefficient, also called a beta, scaled to a typical move so the ten drivers share a scale. The number is percentage points of monthly excess return.

The whisker is the 95% range, from Newey-West standard errors (HAC). Adjusted R² is R² after a penalty for ten drivers, so a short window cannot look precise merely because the regression has many slopes.

```sql industries
select distinct industry_code, industry_name
from study.coefficient
order by industry_name
```

<Dropdown
  data={industries}
  name=industry
  value=industry_code
  label=industry_name
  defaultValue="Enrgy"
  title="Industry"
/>

<ButtonGroup name=window title="Window" defaultValue="all_years">
  <ButtonGroupItem valueLabel="All years" value="all_years" defaultValue="all_years" />
  <ButtonGroupItem valueLabel="Since March 2022" value="since_2022_hikes" />
</ButtonGroup>

```sql result_line
select
    printf(
        'The strongest link, with the other drivers held fixed, is %s, at %.1f percentage points of monthly excess return for a typical move (a range of %.1f to %.1f). R² is %.2f and adjusted R² is %.2f over %.0f months.',
        lead.driver_name,
        lead.beta_sd * 100,
        lead.ci_low * 100,
        lead.ci_high * 100,
        fit.r_squared,
        fit.r_squared_adj,
        fit.n_months
    ) as sentence,
    fit.n_months
from study.coefficient as lead
inner join study.regression_fit as fit
    on lead.industry_code = fit.industry_code
   and lead.window_id = fit.window_id
where lead.industry_code = '${inputs.industry.value}'
  and lead.window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
order by abs(lead.beta_sd) desc
limit 1
```

{#if inputs.window === 'since_2022_hikes'}

These estimates use the months since March 2022 only. With <Value data={result_line} column=n_months /> months, the estimates are rough and the intervals are wide.

{/if}

## The regression

<Value data={result_line} column=sentence />

```sql coefficients
select driver_name, beta_sd, ci_low, ci_high, sort_order
from study.coefficient
where industry_code = '${inputs.industry.value}'
  and window_id = case
    when '${inputs.window}' in ('all_years', 'since_2022_hikes')
      then '${inputs.window}'
    else 'all_years'
  end
order by sort_order
```

<CoefficientChart data={coefficients} />

The dot is the link for a typical move in that driver, in percentage points of monthly excess return, with the other nine kept in the calculation. The whisker is the 95% range around that estimate. Holding the other drivers fixed is arithmetic: it does not mean those months paused, and it does not mean the driver caused the move.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

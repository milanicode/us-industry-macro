---
title: Controlled effects
sidebar_position: 3
---

Each industry has one ordinary least squares (OLS) regression of its excess return on all ten monthly moves. The coefficient, also called a beta, is scaled to a one-standard-deviation move in that driver so the ten drivers share a scale. The number is percentage points of monthly excess return, and the whisker is the 95 percent interval from Newey-West heteroskedasticity and autocorrelation consistent (HAC) standard errors. Adjusted R² is R² after a penalty for using ten drivers, so a short window cannot look precise merely because the regression has many slopes.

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
        '%s is the largest standardized coefficient, at %.1f percentage points of monthly excess return per one-standard-deviation move. The 95 percent Newey-West interval runs from %.1f to %.1f percentage points. R² is %.2f and adjusted R² is %.2f, over %.0f months.',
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

The dot is the OLS coefficient for a one-standard-deviation move, in percentage points of monthly excess return, with the other nine drivers kept in the regression. Keeping those drivers in the regression is a calculation. It does not mean those months paused, and it does not mean the driver caused the stocks to move.

Source: FRED, Federal Reserve Bank of St. Louis, and Kenneth French's Data Library, Dartmouth College.

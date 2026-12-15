---
title: Methodology
sidebar_position: 6
---

This page answers how the numbers are built, from the monthly moves through to the ranges.

The results describe the months on record. They are not a claim that a driver caused the stocks to move, they are not a forecast of the next month, and they are not a trading signal.

## Method in brief

1. Turn each published series into a monthly move, the change from the previous month.
2. Subtract the one-month Treasury bill, so the result is the excess return rather than the raw gain.
3. Measure the correlation of each industry with each driver.
4. Fit one line per industry on all ten moves together (ordinary least squares, or OLS), and rescale each slope to a typical move. That slope is the coefficient, also called a beta.
5. Follow each pair through time with a rolling correlation of 36 months. There is no rolling regression.
6. Estimate the same regression on two windows: every complete month, and the months since March 2022, when the Federal Reserve began that hiking cycle. The second window is short, so its estimates are rough and its ranges are wide. No overview headline is built from that window alone.

The sections below are the same steps, with the definitions a colleague needs in order to check the work.

## The outcome and the industries

Kenneth French's library groups US stocks into twelve industries and publishes each group's monthly gain, including dividends. The returns are value-weighted, so larger companies count for more.

These groups are close to sectors, and they are not the eleven official sector lists. The file is used because it is free, it has a long history, and it includes dividends.

The twelve groups are everyday consumer goods, big-ticket consumer goods, manufacturing, energy, chemicals, business equipment, telephone and television, utilities, retail and some services, health care and drugs, finance, and Other. Other is the residual group and is not a finding.

The outcome is the excess return: that industry gain minus the gain on a one-month Treasury bill. The bill is what an investor could earn while taking almost no risk. Subtracting it keeps a month from looking like an industry response when cash itself paid that much.

## The ten drivers

A driver is one of the ten forces. A monthly move is this month's level minus the previous month's level. The study uses moves because the question is what happens when the force changes.

For oil, copper, gold, the dollar, and inflation, the move is a percent change, `(this month − last month) / last month`. A result of 0.08 is an 8 percent rise.

Yields, the corporate borrowing premium, and unemployment are already in percent, so the move is a difference in percentage points. A move from 4.0 to 4.2 is +0.2. The VIX is an index, so its move is a change in points.

```sql oil_scale
select printf(
    'One standard deviation of the monthly oil move, over all years, is %.1f%% of the oil price.',
    typical_move * 100
) as sentence
from study.coefficient
where industry_code = 'Enrgy'
  and driver_id = 'oil'
  and window_id = 'all_years'
```

<Value data={oil_scale} column=sentence /> That figure is a typical oil move. The coefficients on the controlled-effects page are a different object: each one is scaled by that driver's standard deviation and then reported in percentage points of monthly excess return, so a doubling of oil is not compared with a one-point move in the VIX.

Oil is the price of US crude, West Texas Intermediate, in dollars per barrel. Energy firms sell it, and many other firms buy fuel.

Oil is a daily series, and the month uses the last published price. The same rule covers the VIX, the 2-year yield, the 10-year yield, the dollar, and the corporate borrowing premium. The series skips holidays, and the last print stands for the month.

Copper is the world price of copper. Gold is the export price index for nonmonetary gold, an official index rather than a quote in dollars per ounce.

FRED publishes copper (`PCOPPUSDM`) and gold (`IQ12260`) only as monthly series, so both stay monthly. There is no daily print to take at month-end.

Market fear is the VIX, a traded gauge of how much investors will pay to protect themselves against a drop in US stocks over the next month. The long-term rate is the 10-year Treasury yield.

The short-term rate is the 2-year yield, which moves when investors change their guess about Federal Reserve policy. The policy rate sits still and then jumps, so it is not the column.

The dollar is the broad dollar index. The corporate borrowing premium is the extra yield a medium-quality company pays over the 10-year Treasury.

Unemployment is the share of the labor force without a job. Inflation is the Consumer Price Index.

Inflation and unemployment for January describe January, even though both are published in February. The main tables keep that economic month. A check shifts the two series forward one month, onto the release month, and the comparison is below.

```sql alignment
select caption as sentence
from study.chart_copy
where chart_id = 'release_month'
  and window_id = 'all_years'
```

<Value data={alignment} column=sentence />

`USREC` marks months the National Bureau of Economic Research later called recessions. The flag is a label on the month. It is shaded on the rolling chart and left out of the regression, because the dates are assigned after the fact and a yes or no is not on the same scale as a percent change in oil.

## Correlation and the regression

A correlation has no units, so oil can be compared with a yield. Positive means the excess return and the driver usually rose in the same months.

Ordinary least squares (OLS) draws one line for the industry using all ten moves at once, plus an intercept. The coefficient on one driver is the slope when the other nine stay in the regression. Markets often call that slope a beta.

"Stay in the regression" is arithmetic. It is not a claim that history paused the other nine.

The reported coefficient is that slope times the driver's standard deviation in the window, which puts the result in percentage points of monthly excess return per typical move. The 95% range is the scaled coefficient plus or minus 1.96 Newey-West HAC standard errors.

The lag length is the floor of 4 times (T / 100) to the power 2/9, at least 1, with the Newey-West finite-series correction on. Monthly returns are correlated with their own past and their variance changes, so the usual OLS standard errors would be a poor range.

## Fit, collinearity, and the two windows

R², between 0 and 1, is the share of excess-return variation lined up with all ten moves in that window. Adjusted R² uses the same fit and subtracts a penalty for the ten drivers, which matters when the window is short.

On the since-March-2022 window the same ten drivers are used and the month count is smaller, so the estimates are rough and the ranges are wide. The pages show that month count beside the results, and they show a note when that window is selected.

The variance inflation factor (VIF) for a driver is high when the other nine already predict it. A VIF above about 5 is the level at which the coefficient is hard to separate from the other drivers.

A lower value, including one near 3, is not treated as a problem. Correlated drivers, especially the two yields, can still make a correlation and a coefficient disagree.

All years uses every complete month. Since March 2022 starts at the hiking cycle. A 36-month rolling correlation is computed for every industry and driver.

```sql open_note
select coalesce(
    string_agg(
        plain_name || ' uses ' || series_id || '. ' || selection_note,
        ' '
    ) filter (where selection_note is not null),
    'None. Every series named in the decisions downloaded.'
) as note
from study.series
```

Open decisions: <Value data={open_note} column=note />

The choices among series, and the alternatives that were set aside, are in `docs/decisions.md`.

## How the warehouse is built

The path is ELT: extract the files, load the unchanged copies, then transform them.

Python only downloads. dbt, the transform tool, builds the star schema in that warehouse. In a star schema, dimension tables describe the month, the industry, and the series, and fact tables hold the measured industry returns and the driver moves.

The monthly mart, `monthly_panel`, places the excess return beside the ten moves for every industry-month in which all ten moves exist. statsmodels then writes the correlations, the coefficients, the ranges, and the variance inflation factors.

The full warehouse, including the raw FRED observations and the raw French returns, is written to `data/build/warehouse.duckdb` and is not committed. The file that is committed, `data/study.duckdb`, keeps the derived study tables only. It has no raw schema.

The dollar index starts in 2006, later than gold (December 1984) and later than the corporate borrowing premium (January 1986). The study starts at the first month in which all ten moves exist. An older dollar index is not spliced on.

Each refresh downloads the files again, rebuilds every model, refits the statistics, and stops if the latest month is missing or more than three months behind the calendar month. French, the consumer price index, and unemployment publish with a lag. The three-month check allows that lag and still catches a broken download.

## Glossary

| Term | Meaning |
| --- | --- |
| Excess return | The industry's monthly gain, including dividends, minus the gain on a one-month Treasury bill. |
| Beta | The OLS coefficient on a driver, reported as percentage points of monthly excess return per typical move. |
| Coefficient | The slope from the regression. Here it is the same number as the beta. |
| Correlation | A number from −1 to +1 for whether two series rose in the same months. It has no units. |
| OLS | Ordinary least squares: one line through the excess return and all ten monthly moves. |
| R² | The share of excess-return variation lined up with all ten moves. 0 means none of it. 1 means all of it. |
| Adjusted R² | R² with a penalty for the ten drivers, so a short window is not read as a tighter fit than it is. |
| HAC standard errors | Heteroskedasticity and autocorrelation consistent standard errors. The ranges use the Newey-West version. |
| Newey-West | The HAC estimator used here. The lag length comes from the rule of thumb above. |
| VIF | Variance inflation factor. A value above about 5 means the coefficient is hard to separate. A lower value is not treated as a problem. |
| Star schema | Dimensions for month, industry, and series, with facts for the measured returns and driver moves. |
| Fact | A measurement table: the industry returns and the driver months in the full warehouse. |
| Dimension | A description table: month, industry, or series. |
| Mart | The wide monthly table the statistics are calculated from, `monthly_panel`. |
| ELT | Extract, load, then transform. Download first, store the copies, then shape them. |
| Driver | One of the ten forces. |
| Monthly move | This month's level minus the previous month's level. For a daily series the level is the last observation in the month. |
| Standard deviation | The usual size of a driver's ups and downs. One standard deviation is the typical move the coefficients are scaled to. |

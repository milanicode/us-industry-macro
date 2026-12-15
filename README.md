# US industry macro study

Twelve US industries, scored by excess return (the monthly gain minus the one-month Treasury bill), set against ten public macroeconomic drivers.

The pages are built from the committed study database. GitHub Pages serves them only after the setup under Deploying on GitHub has been completed and the workflow has succeeded. Until that run has succeeded, `https://milanicode.github.io/us-industry-macro/` is not the study.

![Overview of the study, with the findings and the all-years correlation heatmap](docs/overview.png)

## Key findings

<!-- snapshot:start -->
The study runs from February 2006 through October 2026, 248 complete months. Energy is the industry whose monthly excess return moves most with oil. Over 248 months the correlation is 0.60, and a one-standard-deviation oil move lines up with 3.5 percentage points of monthly excess return (95 percent Newey-West interval 1.6 percentage points to 5.4 percentage points). A rise in market fear pulls industry excess returns down. All twelve industries have a negative correlation with the VIX over 248 months, and the strongest of those correlations is -0.72 for Other. Holding the other drivers in the regression, a one-standard-deviation rise in the VIX lines up with -3.2 percentage points of monthly excess return for Big-ticket consumer goods (95 percent Newey-West interval -4.8 percentage points to -1.7 percentage points). Utilities and finance do not answer interest rates in the same way. Over 248 months, utilities have a correlation of -0.17 with the long-term rate and 0.00 with the short-term rate. Finance has a correlation of 0.20 with the long-term rate and 0.17 with the short-term rate. In the regression, a one-standard-deviation rise in the long-term rate lines up with -1.6 percentage points of monthly excess return for utilities, and a one-standard-deviation rise in the short-term rate lines up with -0.4 percentage points of monthly excess return for finance. The largest change since March 2022 is the correlation between Other and the long-term rate, which is -0.62 over 55 months, compared with 0.05 over all 248 months. The shorter window is a rough estimate, and its intervals are wide. Other has the highest share of monthly excess-return variation lined up with the ten drivers. R² is 0.63 and adjusted R² is 0.62, over 248 months.
<!-- snapshot:end -->

## The question

When oil, copper, gold, market fear, the 2-year yield, the 10-year yield, the corporate borrowing premium, the dollar, unemployment, or inflation moves in a month, which of twelve US industries move with it?

The outcome is the excess return. A correlation, a number from −1 to +1, says whether the excess return and one driver usually rose in the same months. A coefficient, also called a beta, is the ordinary least squares (OLS) slope when all ten monthly moves are in the regression together. The pages scale that slope to a one-standard-deviation move and report it in percentage points of monthly excess return. The 95 percent interval around it uses Newey-West heteroskedasticity and autocorrelation consistent (HAC) standard errors. R² is the share of excess-return variation lined up with the ten moves, and adjusted R² is that share after a penalty for the ten drivers. None of these numbers is a claim that a driver caused the stocks to move, a forecast, or a trading signal.

## Data

A driver is one of the ten forces. A monthly move is this month's level minus the previous month's level. Oil, copper, gold, the dollar, and inflation use a percent change. Yields, the corporate borrowing premium, and unemployment use a difference in percentage points. The VIX uses a difference in index points.

Every daily series uses the last observation in the month. Oil is one of those daily series. Copper (`PCOPPUSDM`) and gold (`IQ12260`) stay monthly because FRED publishes each of them only as a monthly series. Unemployment and inflation are monthly prints as well, and the main tables keep them on the economic month: January's index describes January.

| Driver | Series | Monthly move |
| --- | --- | --- |
| Oil | `DCOILWTICO` | Percent change from the last price in the previous month to the last price in this month |
| Copper | `PCOPPUSDM` | Percent change in the published monthly price. FRED does not publish a daily series. |
| Market fear (VIX) | `VIXCLS` | Change in index points, from the last print in the month |
| Long-term rate | `DGS10` | Change in percentage points, from the last print in the month |
| Short-term rate | `DGS2` | Change in percentage points, from the last print in the month |
| Dollar | `DTWEXBGS` | Percent change, from the last print in the month |
| Gold | `IQ12260` | Percent change in the monthly export price index. FRED does not publish a daily series. |
| Corporate borrowing premium | `BAA10Y` | Change in percentage points, from the last print in the month |
| Unemployment | `UNRATE` | Change in percentage points, on the economic month |
| Inflation | `CPIAUCSL` | Percent change in the consumer price index, on the economic month |

The industries are Kenneth French's twelve: everyday consumer goods, big-ticket consumer goods, manufacturing, energy, chemicals, business equipment, telephone and television, utilities, retail and some services, health care and drugs, finance, and Other. The returns are value-weighted and include dividends. `USREC` marks recession months. It is a label on the rolling chart, not an eleventh driver.

The series choices, the release-month check, and the alternatives that were set aside, are in [docs/decisions.md](docs/decisions.md).

## Method

The monthly mart places each industry's excess return beside the ten moves for every month in which all ten exist. That month is the first time the broad dollar index can be differenced, in early 2006, which is later than gold and later than the corporate borrowing premium. Two windows are estimated: all years, and the months since March 2022, when the Federal Reserve began that hiking cycle. Both windows keep all ten drivers. The since-March-2022 results are shown with their month count and with adjusted R² beside R². When that window is selected, the pages say that the estimates are rough and the intervals are wide. The overview is not a headline built only on that window.

OLS fits one line per industry. The coefficient is then multiplied by the driver's standard deviation so the ten slopes share a scale, and the result is read in percentage points of monthly excess return per one-standard-deviation move. The 95 percent interval uses Newey-West HAC standard errors, with a lag length of the floor of 4 times (T / 100) to the power 2/9. A 36-month rolling correlation shows the same pairs through time, with recession months shaded. The variance inflation factor (VIF) measures how predictable each driver is from the other nine. A VIF above about 5 means the coefficient is hard to separate from the other drivers. A lower value is not treated as a problem.

Inflation and unemployment stay on the economic month in the main tables. A robustness check shifts them forward one month, to the release month, and the result is on the method page and in [docs/decisions.md](docs/decisions.md).

## Architecture

The path is ELT: extract the files, load the unchanged copies, then transform them.

```mermaid
flowchart LR
  fred[FRED]
  french[Kenneth French]
  extract[Python extract]
  duckdb[DuckDB]
  dbt[dbt star schema]
  stats[statsmodels]
  site[Evidence]
  fred --> extract
  french --> extract
  extract --> duckdb
  duckdb --> dbt
  dbt --> stats
  stats --> site
```

A star schema keeps dimensions for the month, the industry, and the series, and facts for the measured returns and driver moves. The monthly mart is the wide table the statistics read. The full warehouse holds the raw copies while the models run. The committed database does not.

| Layer | Role | Tool |
| --- | --- | --- |
| Source | Public series | FRED and Kenneth French |
| Extract | Download unchanged copies | Python, uv, httpx, Polars |
| Full warehouse | Raw copies plus every model, not committed | DuckDB, `data/build/warehouse.duckdb` |
| Study database | Derived study tables only | DuckDB, `data/study.duckdb` |
| Transform | Star schema and the monthly mart | dbt |
| Model | Correlations, OLS, HAC intervals, VIFs | statsmodels |
| Dashboard | The six pages | Evidence |
| Refresh | Monthly run and Pages | GitHub Actions |

Raw files are not in the repository. The French library asks people not to redistribute its files, so the download stays on the machine that runs the refresh, under `data/raw`, which is gitignored. The full warehouse, which still contains those raw FRED observations and raw French returns, is gitignored at `data/build/warehouse.duckdb`. The committed database, `data/study.duckdb`, holds only the derived study tables: `monthly_panel` for the study window, `pair_correlation`, `coefficient`, `regression_fit`, `rolling_correlation`, `driver_correlation`, `driver_vif`, `finding`, `chart_copy`, `recession_span`, `series`, `industry`, `month`, and `open_decision`. It has no raw schema.

## Run it locally

`FRED_API_KEY` is read from the environment. The command never prints it. A local `.env` file is optional and is not committed. The name is in `.env.example`.

```bash
uv sync
npm ci --prefix bi
uv run refresh
npm run sources --prefix bi && npm run build --prefix bi
uv run pytest
```

`uv run refresh` rebuilds `data/build/warehouse.duckdb`, writes the slim study database to `data/study.duckdb`, and refreshes the key findings above. The site is written to `bi/build`. Two guest queries, with a comment on each selected column, run against the committed study database and do not need a key:

```bash
duckdb data/study.duckdb < queries/guest.sql
```

## Deploying on GitHub

The workflow in `.github/workflows/refresh.yml` builds the site on every push to `main` and refreshes the data on a schedule and when someone runs it by hand. It does not create the repository, and it does not turn GitHub Pages on by itself.

1. Create a repository secret named `FRED_API_KEY` and set it to the free key from the St. Louis Fed. The scheduled refresh reads that secret and does not print it. A push that only builds the site does not need the key, because it reads `data/study.duckdb`.
2. In the repository settings, set the Pages source to GitHub Actions.
3. Run the `refresh` workflow once from the Actions tab so the first data build can commit the study database. After that, a push to `main` runs `build-and-deploy`, which builds Evidence with the base path `/us-industry-macro` and deploys the site. The data refresh stays on the schedule, 12:00 UTC on the 7th of each month (09:00 in America/Sao_Paulo), and on manual dispatch. That job commits `data/study.duckdb` and pushes it when the branch accepts the push. A protected `main` rejects the token, the job does not force-push, and the job still succeeds. The push cannot start another refresh, so the commit does not loop.

When those three steps are done and the deploy job has succeeded, the site is at `https://milanicode.github.io/us-industry-macro/`. A missing key, a failed download, or a month more than three months behind the calendar stops the refresh, and the previous site stays up.

## Glossary

**Excess return.** The industry's monthly gain, including dividends, minus the gain on a one-month Treasury bill.

**Beta.** The OLS coefficient on a driver, reported here as percentage points of monthly excess return per one-standard-deviation move.

**Coefficient.** The slope from the regression. Here it is the same number as the beta, in percentage points of monthly excess return per one-standard-deviation move.

**Correlation.** A number from −1 to +1 for whether two series rose in the same months. It has no units.

**OLS.** Ordinary least squares, one line through the excess return and all ten monthly moves.

**R².** The share of excess-return variation lined up with all ten moves.

**Adjusted R².** R² with a penalty for the ten drivers. It is reported beside R².

**HAC standard errors.** Heteroskedasticity and autocorrelation consistent standard errors. The intervals use the Newey-West version.

**Star schema.** Dimensions for month, industry, and series, with facts for the measured returns and driver moves.

**Fact.** A measurement table: industry returns, or driver months, in the full warehouse.

**Dimension.** A description table: month, industry, or series.

**Mart.** The wide monthly table the statistics are calculated from, `monthly_panel`.

**ELT.** Extract, load, then transform.

**VIF.** Variance inflation factor. A value above about 5 means a driver is predictable from the other nine, so its coefficient is hard to separate. A lower value is not treated as a problem.

## Sources

FRED series, each on its own page at the St. Louis Fed:

- [Oil](https://fred.stlouisfed.org/series/DCOILWTICO)
- [Copper](https://fred.stlouisfed.org/series/PCOPPUSDM)
- [Market fear](https://fred.stlouisfed.org/series/VIXCLS)
- [Long-term rate](https://fred.stlouisfed.org/series/DGS10)
- [Short-term rate](https://fred.stlouisfed.org/series/DGS2)
- [Dollar](https://fred.stlouisfed.org/series/DTWEXBGS)
- [Gold](https://fred.stlouisfed.org/series/IQ12260)
- [Corporate borrowing premium](https://fred.stlouisfed.org/series/BAA10Y)
- [Unemployment](https://fred.stlouisfed.org/series/UNRATE)
- [Inflation](https://fred.stlouisfed.org/series/CPIAUCSL)
- [Recession label](https://fred.stlouisfed.org/series/USREC)

Kenneth French's data library and industry definitions are at Dartmouth: [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), [12-industry definitions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_12_ind_port.html). The download used in the refresh is `12_Industry_Portfolios_CSV.zip` plus the monthly factors file. This repository does not copy the industry-code appendix. The French library asks people not to redistribute its files, so the raw zip stays out of git. The committed database is the derived study, and the guest query does not need a key.

## License

The code is MIT. See `LICENSE`. The key is not in the repository.

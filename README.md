# US industry macro study

Twelve US industries, compared by excess return (the monthly stock gain, including dividends, minus the one-month Treasury bill), against ten public forces such as oil, interest rates, the dollar, and market fear.

The dashboard is live at [https://milanicode.github.io/us-industry-macro/](https://milanicode.github.io/us-industry-macro/).

![Overview of the study, with the five findings and the correlation heatmap](docs/overview.png)

## TL;DR

- Energy stocks behave like a bet on oil. In a month when oil moves by a typical amount, about 12% of the price, energy's excess return is 3.5 percentage points higher than usual.
- When market fear spikes, all twelve industries fall together, and big-ticket consumer goods fall hardest.
- Utilities fall when long-term rates rise. Finance does not show a clean gain when short rates rise.
- A stronger dollar lines up with weaker chemicals and manufacturing, and costlier corporate borrowing lines up with weaker manufacturing and big-ticket goods.
- The five patterns are a scale for hedging, allocation, and scenario planning.

## Why this matters

**Allocation and hedging.** A portfolio, meaning a set of holdings, that includes energy is in large part a bet on oil. A manager who already holds that exposure, or who buys fuel, can see the size of the overlap before adding a hedge or changing the mix.

**Exporters and commodity buyers.** Chemicals and manufacturing have moved against the dollar, and energy has moved with oil. Treasury and operations can treat a sharper dollar, or a sharper oil price, as a risk they already have a scale for.

**FP&A scenario planning.** The coefficients are a scale for an ordinary month: about 12% in the oil price, a typical jump in fear, a typical widening in credit. Planners can ask what a move of that size has meant for the industries they sell to or buy from.

## Key findings

Each card uses the full window, February 2006 through October 2026. The numbers between the markers are computed from the study tables, so a refresh can replace them.

<!-- snapshot:start -->
The study covers February 2006 through October 2026, 248 complete months.

### Energy stocks behave largely like a bet on oil

**What the data shows.** Over 248 months the correlation is 0.60, which means energy and oil usually rose in the same months. In a month when oil moves by a typical amount, about 12% (11.8% of the oil price), the excess return is 3.5 percentage points higher than usual (a range of 1.6 to 5.4).

**What it means for a business.** A likely reason is that energy revenues track the oil price, so the sector is an oil exposure a firm can hedge or tilt.

**See it.** The [heatmap](https://milanicode.github.io/us-industry-macro/heatmap) and [controlled effects](https://milanicode.github.io/us-industry-macro/effects).

### When market fear spikes, industries fall together

**What the data shows.** All twelve industries moved against market fear (the VIX) over 248 months. Holding the other drivers fixed, big-ticket consumer goods stand out: the excess return is 3.2 percentage points lower than usual on a typical rise (a range of -4.8 to -1.7).

**What it means for a business.** Diversification has limits in a panic, and a likely reason big-ticket goods fall hardest is that consumers postpone large purchases.

**See it.** The [heatmap](https://milanicode.github.io/us-industry-macro/heatmap).

### Utilities fall when long-term rates rise, and finance does not show a clean short-rate gain

**What the data shows.** Over 248 months utilities correlate -0.17 with the long-term rate and 0.00 with the short-term rate. A typical long-rate rise leaves the excess return 1.6 percentage points lower than usual.

**What it means for a business.** Finance correlates 0.20 with the long-term rate and 0.17 with the short-term rate. A lending margin is a plausible reason for the positive long-rate link, but the controlled short-rate link is -0.4 and includes zero, so the data does not show banks earning more. Higher long rates plausibly make utility dividends less attractive.

**See it.** [Controlled effects](https://milanicode.github.io/us-industry-macro/effects).

### A stronger dollar lines up with weaker chemicals

**What the data shows.** Chemicals move against the dollar: correlation -0.61 over 248 months, and a typical rise leaves the excess return 1.3 percentage points lower than usual (a range of -1.8 to -0.7).

**What it means for a business.** A likely reason is that a stronger dollar makes US exports more expensive. Manufacturing moves the same way. That is the currency exposure for an exporter and for an FP&A scenario.

**See it.** The [heatmap](https://milanicode.github.io/us-industry-macro/heatmap).

### Costlier corporate borrowing hits manufacturing and big-ticket consumer goods

**What the data shows.** Manufacturing has the strongest correlation with the corporate borrowing premium, -0.56 over 248 months. Holding the other drivers fixed, big-ticket consumer goods stand out: the excess return is 2.9 percentage points lower than usual (a range of -4.7 to -1.1).

**What it means for a business.** A likely reason is that when credit gets more expensive, capital-intensive and credit-financed businesses suffer.

**See it.** [Controlled effects](https://milanicode.github.io/us-industry-macro/effects).
<!-- snapshot:end -->

## How to read the numbers

The examples are from the full window of 248 months. A later section says what the study is not, so the definitions here stay short.

| Term | What it means in plain words | Example from this study |
| --- | --- | --- |
| Excess return | The monthly stock gain, including dividends, minus the one-month Treasury bill. It is the gain over cash. | Energy's result is how far those stocks beat cash. |
| Correlation | A number from −1 to +1. Positive means the two usually rose in the same months. | Energy and oil: 0.60. |
| Coefficient (beta) per typical move | How many percentage points of excess return line up with a driver move of ordinary size, with the other nine drivers held fixed. | A typical oil move, about 12% of the price (11.8% here), lines up with 3.5 points for energy. |
| 95% interval | The range the estimate is likely to sit in. It allows for monthly data that are messy and related to their own past (a Newey-West, or HAC, interval). | Energy and oil: 1.6 to 5.4 points. |
| R² and adjusted R² | The share of an industry's ups and downs lined up with all ten drivers. Adjusted R² subtracts a penalty for using ten drivers, which matters in a short window. | Manufacturing: 0.62 and 0.60. Other fits higher, at 0.63 and 0.62, and is not a finding. |
| Since March 2022 | A second window, from the month the Federal Reserve began that hiking cycle. Same ten drivers, fewer months. | 55 months. The estimates are rough and the intervals are wide, so no headline uses this window alone. |

## The data

A driver is one of the ten forces. A monthly move is this month's level minus the previous month's level. Oil, copper, gold, the dollar, and inflation use a percent change.

Yields, the corporate borrowing premium, and unemployment use a difference in percentage points. The VIX, a gauge of expected stock-market swings, uses a difference in index points.

Every daily series uses the last observation in the month. Copper and gold stay monthly because FRED publishes each of them only as a monthly series.

| Driver | Series | Monthly move | Why a business cares |
| --- | --- | --- | --- |
| Oil | `DCOILWTICO` | Percent change from the last price in the previous month to the last price in this month | Fuel costs and energy revenues |
| Copper | `PCOPPUSDM` | Percent change in the published monthly price. FRED does not publish a daily series. | Industrial demand. It is not a month-end price. |
| Market fear (VIX) | `VIXCLS` | Change in index points, from the last print in the month | A panic, when holdings fall together |
| Long-term rate | `DGS10` | Change in percentage points, from the last print in the month | The discount on long-lived dividends, such as utilities |
| Short-term rate | `DGS2` | Change in percentage points, from the last print in the month | The path investors expect for Federal Reserve policy |
| Dollar | `DTWEXBGS` | Percent change, from the last print in the month | Export prices and revenue earned abroad |
| Gold | `IQ12260` | Percent change in the monthly export price index. FRED does not publish a daily series. | A monthly safe-haven gauge, not a price in dollars per ounce |
| Corporate borrowing premium | `BAA10Y` | Change in percentage points, from the last print in the month | The extra cost of credit for companies |
| Unemployment | `UNRATE` | Change in percentage points, on the economic month | Household demand |
| Inflation | `CPIAUCSL` | Percent change in the consumer price index, on the economic month | Costs, and the real value of revenue |

The industries are Kenneth French's twelve. The returns are value-weighted, so larger companies count for more, and they include dividends.

Recession months, from `USREC`, are a label on the rolling chart, not an eleventh driver. Other is the residual group and is not a finding.

| Industry | In plain words |
| --- | --- |
| Everyday consumer goods | Food, clothing, and other goods people buy often. |
| Big-ticket consumer goods | Cars, furniture, and other purchases a household can postpone. |
| Manufacturing | Firms that make industrial goods. |
| Energy | Firms that produce and sell oil, gas, and related fuel. |
| Chemicals | Firms that make chemicals. |
| Business equipment | Computers and related hardware. |
| Telephone and television | Firms that transmit telephone and television signals. |
| Utilities | Firms that supply electricity, gas, or water. |
| Retail and some services | Stores and some of the services people buy in person. |
| Health care and drugs | Health care firms and drug companies. |
| Finance | Banks, insurers, and other financial firms. |
| Other | Firms that do not fall in the other eleven groups. |

The series choices, and the alternatives that were set aside, are in [docs/decisions.md](docs/decisions.md).

## Method in brief

1. Turn each published series into a monthly move, the change from the previous month.
2. Subtract the one-month Treasury bill, so the result is the excess return rather than the raw gain.
3. Measure the correlation of each industry with each driver.
4. Fit one line per industry on all ten moves together (ordinary least squares, or OLS). Rescale each slope to a typical move. That slope is the coefficient, also called a beta.
5. Follow each pair through time with a rolling correlation of 36 months.
6. Estimate the same regression on two windows: all 248 months, and the 55 months since March 2022.

<details>
<summary>Technical details for checking the work</summary>

The 95% interval uses Newey-West standard errors, also called HAC standard errors, which allow monthly residuals to be related to their own past and to change variance. The lag length is the floor of 4 times (T / 100) to the power 2/9, and at least 1.

A variance inflation factor (VIF) above about 5 means a driver is predictable from the other nine, so its coefficient is hard to separate. The highest value on the full window is 2.91, on the short-term rate, and it is not flagged.

Inflation and unemployment stay on the economic month: January's price index stays with January's returns. The release-month check, which shifts those two series forward one month, is on the [method page](https://milanicode.github.io/us-industry-macro/method) and in [docs/decisions.md](docs/decisions.md).

</details>

## What this study is not

> These figures describe the months on record. They are not causation, not a forecast, and not a trading signal. A link means the two series moved together, not that one produced the other.

Three limits are real:

- Copper and gold exist only as monthly series, so they are not month-end prices.
- The window since March 2022 has 55 months, so those estimates are rough and the intervals are wide. No headline uses that window alone.
- The drivers move together. The highest variance inflation factor on the full window is 2.91, below the flag of about 5, but a simple correlation can still give two drivers credit for one shared move.

Business readings above are offered as plausible reasons. They are not proven causes.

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

A star schema keeps dimensions for the month, the industry, and the series, and facts for the measured returns and driver moves. The monthly mart is the wide table the statistics read.

The full warehouse holds the raw copies while the models run. The committed database does not.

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

Raw files are not in the repository. The French library asks people not to redistribute its files, so the download stays on the machine that runs the refresh, under `data/raw`, which is gitignored.

The full warehouse, which still contains those raw FRED observations and raw French returns, is gitignored at `data/build/warehouse.duckdb`. The committed database, `data/study.duckdb`, holds only the derived study tables: `monthly_panel` for the study window, `pair_correlation`, `coefficient`, `regression_fit`, `rolling_correlation`, `driver_correlation`, `driver_vif`, `finding`, `chart_copy`, `recession_span`, `series`, `industry`, `month`, and `open_decision`. It has no raw schema.

## Run it locally

`FRED_API_KEY` is read from the environment and is never printed. A local `.env` file is optional and is not committed. The name is in `.env.example`.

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
3. Run the `refresh` workflow once from the Actions tab. It downloads the series, rebuilds the study database, runs the tests, and commits `data/study.duckdb`. In the same run, the `build` job builds Evidence with the base path `/us-industry-macro`, and the `deploy` job publishes it.

Pushes to `main` rebuild and redeploy the site without refreshing the data. The refresh itself runs at 12:00 UTC on the 7th of each month (09:00 in America/Sao_Paulo).

If `main` is protected, the refresh cannot push its commit. It does not force-push, and the site is then built from the last committed database.

When those three steps are done and the deploy job has succeeded, the site is at `https://milanicode.github.io/us-industry-macro/`. A missing key, a failed download, or a month more than three months behind the calendar stops the refresh, and the previous site stays up.

## Glossary

| Term | Meaning |
| --- | --- |
| Excess return | The industry's monthly gain, including dividends, minus the gain on a one-month Treasury bill. |
| Correlation | A number from −1 to +1 for whether two series rose in the same months. It has no units. |
| Beta | The OLS coefficient on a driver, reported as percentage points of monthly excess return per typical move. |
| Coefficient | The slope from the regression. In this study it is the same number as the beta. |
| OLS | Ordinary least squares: one line through the excess return and all ten monthly moves. |
| R² | The share of excess-return variation lined up with all ten moves. |
| Adjusted R² | R² with a penalty for the ten drivers. It is reported beside R². |
| HAC standard errors | Heteroskedasticity and autocorrelation consistent standard errors. The intervals use the Newey-West version. |
| VIF | Variance inflation factor. A value above about 5 means a driver is predictable from the other nine, so its coefficient is hard to separate. A lower value is not treated as a problem. |
| Star schema | Dimensions for month, industry, and series, with facts for the measured returns and driver moves. |
| Fact | A measurement table: industry returns, or driver months, in the full warehouse. |
| Dimension | A description table: month, industry, or series. |
| Mart | The wide monthly table the statistics are calculated from, `monthly_panel`. |
| ELT | Extract, load, then transform. |
| Driver | One of the ten forces. |
| Monthly move | This month's level minus the previous month's level, as a percent change or a difference. For a daily series the level is the last observation in the month. |
| Standard deviation | The usual size of a driver's ups and downs in the window. One standard deviation is the typical move the coefficients are scaled to. |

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

Kenneth French's data library and industry definitions are at Dartmouth: [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), [12-industry definitions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_12_ind_port.html). The download used in the refresh is `12_Industry_Portfolios_CSV.zip` plus the monthly factors file.

This repository does not copy the industry-code appendix. The French library asks people not to redistribute its files, so the raw zip stays out of git. The committed database is the derived study, and the guest query does not need a key.

## License

The code is MIT. See `LICENSE`. The key is not in the repository.

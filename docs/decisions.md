# Data decisions

Each row is a choice the tables keep, the alternative that was set aside, and why. A refresh that has to use a different series records that under Open, and the method page reads the same note from the study database.

| Decision | Alternatives | Reason |
| --- | --- | --- |
| Gold is the export price index `IQ12260` | London dollar fix `GOLDAMGBD228NLBM`; a dollar-per-ounce quote | The London fix returns an error from FRED and is discontinued. The index is an official monthly series from December 1984. FRED publishes this gold series only as a monthly number, so the study keeps that monthly print. The move is a percent change in the index, not dollars per ounce. |
| The credit driver is `BAA10Y` | High-yield spread `BAMLH0A0HYM2`; the Baa yield level | `BAA10Y` is already the extra yield over the 10-year and starts in January 1986. FRED keeps only a few years of the high-yield series. The Baa yield level includes the 10-year, so next to `DGS10` it would count interest rates twice. |
| The short rate is the 2-year yield `DGS2` | Federal funds rate `FEDFUNDS` | The policy rate sits still and then jumps. The 2-year moves in the same units as the 10-year, so the two rates can be compared. |
| The dollar is `DTWEXBGS`, from its start in 2006 | Splicing an older, discontinued dollar index | A splice would change the series without saying so. The study starts at the first month in which all ten moves exist. |
| The outcome is the excess return | The total return, with no Treasury-bill subtraction | Subtracting the bill keeps a month from looking like an industry response when cash itself paid that much. |
| Months for inflation and unemployment stay on the economic month | Shifting inflation and unemployment to the release month | January's inflation describes January, even though it is published in February, and unemployment is treated the same way. That economic-month alignment is the main specification. The release-month shift is a check, and the measured result is recorded below. |
| Oil's monthly level is the last daily observation, the same rule as every other daily series | The average of the daily prices | Oil skips holidays, and so do the yields, the VIX, the dollar, and `BAA10Y`. Taking the last print keeps one rule for every daily series. |
| Copper (`PCOPPUSDM`) and gold (`IQ12260`) stay monthly | Inventing a month-end print from a daily series FRED does not publish | FRED publishes each of these only as a monthly series, so there is no daily observation to take at month-end. |
| Recession is a label, shaded on the rolling chart | Including `USREC` as an eleventh regressor | The dates are assigned after the fact. A yes or no is not a monthly move on the same scale as the ten drivers. |
| Intervals use Newey-West HAC standard errors | Ordinary OLS standard errors | Monthly returns are correlated with their own past, and the variance changes, so the usual OLS standard errors are a poor interval. The lag length is the floor of 4 times (T / 100) to the power 2/9, and at least 1. |
| Both windows keep all ten drivers | Dropping a collinear driver in the short window | The comparison across windows stays the same regression. A variance inflation factor above about 5 is the level at which a coefficient is hard to separate. A lower factor is not treated as a problem. |
| Industries are the value-weighted Kenneth French 12 | The 11 sector funds; an equal-weighted French file | The file is free, includes dividends, and has a long history. Value-weighted means larger companies count for more. The twelfth group is named Other. |

## Release-month check

The paragraph between the markers is computed from the tables. January's inflation stays with January's returns in the main specification.

<!-- alignment:start -->
The main tables keep inflation and unemployment on the economic month, so January's price index stays with January's excess returns, across 248 months. Shifting those two series forward one month, to the month they are released, and recomputing the correlations on 247 months changes them by at most 0.19, for Energy and unemployment (0.22 on the economic month, 0.02 on the release month). 6 of the 24 inflation and unemployment correlations change sign.
<!-- alignment:end -->

## Open

A series this refresh could not download under the name above would be listed here.

<!-- open:start -->
None. This refresh downloaded every series named above.
<!-- open:end -->

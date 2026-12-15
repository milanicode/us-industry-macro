"""A small raw copy of the study, so the tests can run without a FRED key."""

from __future__ import annotations

import math
from datetime import date

import polars as pl

from analytics.moves import percent_change
from extract.catalog import DRIVERS, INDUSTRY_CODES

MONTHS = 48
JUNE_2020 = 5

DAILY_SERIES = {"DCOILWTICO", "VIXCLS", "DGS10", "DGS2", "DTWEXBGS", "BAA10Y"}


def add_months(year: int, month: int, step: int) -> tuple[int, int]:
    month += step
    year += (month - 1) // 12
    month = (month - 1) % 12 + 1
    return year, month


def build_fixture() -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame, dict[str, list[float]]]:
    """Return FRED rows, industry gains, Treasury-bill gains, and the expected levels.

    Every daily series, including oil, uses the last observation in the month.
    Copper, gold, unemployment, and inflation use the published monthly number.
    """
    anchors = _anchors()
    expected: dict[str, list[float]] = {}
    for series_id, values in anchors.items():
        if series_id == "USREC":
            continue
        if series_id in DAILY_SERIES:
            expected[series_id] = [_daily_values(series_id, value)[-1] for value in values]
        else:
            expected[series_id] = list(values)

    fred_rows: list[dict] = []
    for series_id, values in anchors.items():
        for index, value in enumerate(values):
            year, month = add_months(2020, 1, index)
            if series_id == "USREC":
                fred_rows.append(
                    {
                        "series_id": series_id,
                        "obs_date": date(year, month, 1),
                        "value": value,
                    }
                )
            elif series_id in DAILY_SERIES:
                for day, observed in zip((10, 20, 28), _daily_values(series_id, value)):
                    fred_rows.append(
                        {
                            "series_id": series_id,
                            "obs_date": date(year, month, day),
                            "value": observed,
                        }
                    )
            else:
                fred_rows.append(
                    {
                        "series_id": series_id,
                        "obs_date": date(year, month, 1),
                        "value": value,
                    }
                )

    industry_rows: list[dict] = []
    bill_rows: list[dict] = []
    oil = expected["DCOILWTICO"]
    for index in range(MONTHS):
        year, month = add_months(2020, 1, index)
        yyyymm = year * 100 + month
        bill_rows.append(
            {
                "month_yyyymm": yyyymm,
                "treasury_bill_percent": -999.0 if index == JUNE_2020 else 0.2,
            }
        )
        for position, code in enumerate(INDUSTRY_CODES):
            if index == 0:
                extra = 0.0
            elif code == "Enrgy":
                extra = 0.5 * percent_change(oil[index], oil[index - 1])
            else:
                extra = 0.01 * math.sin(index / 5 + position)
            industry_rows.append(
                {
                    "month_yyyymm": yyyymm,
                    "industry_code": code,
                    "total_return_percent": (extra + 0.002) * 100,
                }
            )
        if index == 0:
            industry_rows.append(
                {
                    "month_yyyymm": yyyymm,
                    "industry_code": "NoDur",
                    "total_return_percent": -99.99,
                }
            )

    fred = pl.DataFrame(
        fred_rows,
        schema={"series_id": pl.Utf8, "obs_date": pl.Date, "value": pl.Float64},
    )
    industry = pl.DataFrame(
        industry_rows,
        schema={
            "month_yyyymm": pl.Int64,
            "industry_code": pl.Utf8,
            "total_return_percent": pl.Float64,
        },
    )
    treasury_bill = pl.DataFrame(
        bill_rows,
        schema={"month_yyyymm": pl.Int64, "treasury_bill_percent": pl.Float64},
    )
    return fred, industry, treasury_bill, expected


def _anchors() -> dict[str, list[float]]:
    values = {driver.series_id: [] for driver in DRIVERS}
    values["USREC"] = []
    cpi = 260.0
    for index in range(MONTHS):
        values["DCOILWTICO"].append(60 + index * 0.4 + 8 * math.sin(index / 3))
        values["PCOPPUSDM"].append(8000 + index * 20 + 400 * math.sin(index / 4))
        values["VIXCLS"].append(18 + 6 * math.sin(index / 2.5))
        values["DGS10"].append(1.5 + index * 0.03 + 0.2 * math.sin(index / 5))
        values["DGS2"].append(1.2 + index * 0.025 + 0.15 * math.cos(index / 6))
        values["DTWEXBGS"].append(115 + 4 * math.sin(index / 3.5))
        values["IQ12260"].append(180 + index * 0.8 + 6 * math.cos(index / 4))
        values["BAA10Y"].append(1.8 + 0.4 * math.sin(index / 2))
        values["UNRATE"].append(4.5 + 0.8 * math.sin(index / 7))
        values["CPIAUCSL"].append(cpi)
        cpi *= 1.002 + 0.003 * math.sin(index / 2.5)
        values["USREC"].append(1.0 if index in (2, 3) else 0.0)
    return values


def _daily_values(series_id: str, anchor: float) -> list[float]:
    if series_id == "DCOILWTICO":
        # The last day is the month-end level. It is not the mean of the three days.
        return [anchor - 1.0, anchor, anchor + 2.0]
    # The last day is the month-end level. The earlier days are different.
    return [anchor - 0.4, anchor - 0.2, anchor]

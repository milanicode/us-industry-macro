"""Correlations, OLS coefficients, and variance inflation factors.

All of them are calculated from the monthly mart. The pages read the
tables this step writes.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from analytics.alignment import alignment_sentence
from analytics.inference import fit_ols_hac, standardized_interval, variance_inflation_factors
from analytics.narrative import build_chart_copy, build_findings, study_window_sentence
from analytics.windows import ROLLING_MONTHS, WINDOWS, Window
from extract.catalog import move_column


def correlation(left: np.ndarray, right: np.ndarray) -> float:
    """Pearson correlation, clipped to the closed interval from -1 to 1.

    Positive means the two series usually rose in the same months. Negative
    means they usually moved in opposite directions. The number has no units.
    """
    if len(left) < 3:
        raise ValueError("A correlation needs at least three months.")
    if float(np.std(left, ddof=1)) == 0 or float(np.std(right, ddof=1)) == 0:
        raise ValueError("A correlation needs both series to move.")
    value = float(np.corrcoef(left, right)[0, 1])
    return float(min(1.0, max(-1.0, value)))


def fit_statistics(db_path: Path) -> None:
    """Rebuild the correlation, coefficient, VIF, finding, and chart-copy tables."""
    connection = duckdb.connect(str(db_path))
    try:
        panel = connection.execute(
            """
            select *
            from monthly_panel
            order by industry_code, month_end_date
            """
        ).fetchdf()
        drivers = connection.execute(
            """
            select driver_id, plain_name as driver_name, raw_unit_label, sort_order
            from series
            where is_driver
            order by sort_order
            """
        ).fetchdf()
        if panel.empty:
            raise RuntimeError("The monthly mart is empty.")
        if len(drivers) != 10:
            raise RuntimeError("The regression needs all ten drivers.")
        panel["month_end_date"] = pd.to_datetime(panel["month_end_date"])
        move_columns = [move_column(driver_id) for driver_id in drivers["driver_id"]]
        missing = [column for column in move_columns if column not in panel.columns]
        if missing:
            raise RuntimeError(f"The monthly mart is missing {missing}.")

        pair_rows: list[dict] = []
        driver_rows: list[dict] = []
        coefficient_rows: list[dict] = []
        fit_rows: list[dict] = []
        vif_rows: list[dict] = []
        months = panel.drop_duplicates("month_end_date")

        for window in WINDOWS:
            window_panel = _in_window(panel, window)
            window_months = _in_window(months, window).sort_values("month_end_date")
            factors = variance_inflation_factors(window_months, move_columns)
            for driver in drivers.itertuples(index=False):
                column = move_column(driver.driver_id)
                vif_rows.append(
                    {
                        "driver_id": driver.driver_id,
                        "driver_name": driver.driver_name,
                        "window_id": window.window_id,
                        "window_name": window.window_name,
                        "vif": factors[column],
                        "sort_order": int(driver.sort_order),
                    }
                )
            for industry_code, group in window_panel.groupby("industry_code", sort=False):
                group = group.sort_values("month_end_date")
                industry_name = str(group["industry_name"].iloc[0])
                fitted, lags = fit_ols_hac(group, move_columns)
                fit_rows.append(
                    {
                        "industry_code": industry_code,
                        "industry_name": industry_name,
                        "window_id": window.window_id,
                        "window_name": window.window_name,
                        "n_months": int(fitted.nobs),
                        "r_squared": float(fitted.rsquared),
                        "r_squared_adj": float(fitted.rsquared_adj),
                        "n_drivers": len(move_columns),
                        "hac_lags": int(lags),
                    }
                )
                for driver in drivers.itertuples(index=False):
                    column = move_column(driver.driver_id)
                    typical = float(group[column].std(ddof=1))
                    raw_coef = float(fitted.params[column])
                    raw_se = float(fitted.bse[column])
                    beta_sd, se_sd, ci_low, ci_high = standardized_interval(raw_coef, raw_se, typical)
                    pair_rows.append(
                        {
                            "industry_code": industry_code,
                            "industry_name": industry_name,
                            "driver_id": driver.driver_id,
                            "driver_name": driver.driver_name,
                            "window_id": window.window_id,
                            "window_name": window.window_name,
                            "correlation": correlation(
                                group["excess_return"].to_numpy(dtype=float),
                                group[column].to_numpy(dtype=float),
                            ),
                            "sort_order": int(driver.sort_order),
                        }
                    )
                    coefficient_rows.append(
                        {
                            "industry_code": industry_code,
                            "industry_name": industry_name,
                            "driver_id": driver.driver_id,
                            "driver_name": driver.driver_name,
                            "window_id": window.window_id,
                            "window_name": window.window_name,
                            "beta_raw": raw_coef,
                            "beta_sd": beta_sd,
                            "hac_se_raw": raw_se,
                            "hac_se_sd": se_sd,
                            "ci_low": ci_low,
                            "ci_high": ci_high,
                            "typical_move": typical,
                            "raw_unit_label": driver.raw_unit_label,
                            "sort_order": int(driver.sort_order),
                        }
                    )
            driver_rows.extend(_driver_grid(window_months, drivers, window))

        pair = pd.DataFrame(pair_rows)
        coefficient = pd.DataFrame(coefficient_rows)
        fitted_rows = pd.DataFrame(fit_rows)
        vif = pd.DataFrame(vif_rows)
        findings = build_findings(pair, coefficient, fitted_rows, vif)
        chart_copy = _with_notes(build_chart_copy(pair, vif, fitted_rows), panel)
        spans = _recession_spans(months)

        _store(connection, "pair_correlation", pair)
        _store(connection, "driver_correlation", pd.DataFrame(driver_rows))
        _store(connection, "rolling_correlation", _rolling(panel, drivers), dates=("month_end_date",))
        _store(connection, "coefficient", coefficient)
        _store(connection, "regression_fit", fitted_rows)
        _store(connection, "driver_vif", vif)
        _store(connection, "finding", findings)
        _store(connection, "chart_copy", chart_copy)
        _store(connection, "recession_span", spans, dates=("start_date", "end_date"))
        connection.execute("checkpoint")
    finally:
        connection.close()


def _with_notes(chart_copy: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Add the study-window sentence and the release-month check to the chart copy."""
    start = panel["month_end_date"].min()
    end = panel["month_end_date"].max()
    n_months = int(panel["month_end_date"].nunique())
    window_sentence = study_window_sentence(pd.Timestamp(start), pd.Timestamp(end), n_months)
    release = alignment_sentence(panel)
    extra = pd.DataFrame(
        [
            {
                "chart_id": "study_window",
                "window_id": "all_years",
                "title": window_sentence,
                "caption": window_sentence,
            },
            {
                "chart_id": "release_month",
                "window_id": "all_years",
                "title": "Economic month, with a release-month check",
                "caption": release,
            },
        ]
    )
    return pd.concat([chart_copy, extra], ignore_index=True)


def _in_window(frame: pd.DataFrame, window: Window) -> pd.DataFrame:
    if window.start is None:
        return frame.copy()
    start = pd.Timestamp(window.start)
    return frame.loc[frame["month_end_date"] >= start].copy()


def _driver_grid(months: pd.DataFrame, drivers: pd.DataFrame, window: Window) -> list[dict]:
    rows: list[dict] = []
    for left in drivers.itertuples(index=False):
        left_values = months[move_column(left.driver_id)].to_numpy(dtype=float)
        for right in drivers.itertuples(index=False):
            if left.driver_id == right.driver_id:
                value = 1.0
            else:
                value = correlation(
                    left_values,
                    months[move_column(right.driver_id)].to_numpy(dtype=float),
                )
            rows.append(
                {
                    "driver_a_id": left.driver_id,
                    "driver_a_name": left.driver_name,
                    "driver_b_id": right.driver_id,
                    "driver_b_name": right.driver_name,
                    "window_id": window.window_id,
                    "window_name": window.window_name,
                    "correlation": value,
                    "sort_a": int(left.sort_order),
                    "sort_b": int(right.sort_order),
                }
            )
    return rows


def _rolling(panel: pd.DataFrame, drivers: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for _, group in panel.groupby("industry_code", sort=False):
        group = group.sort_values("month_end_date")
        industry_code = str(group["industry_code"].iloc[0])
        industry_name = str(group["industry_name"].iloc[0])
        month_ends = group["month_end_date"].to_numpy()
        outcome = group["excess_return"]
        for driver in drivers.itertuples(index=False):
            column = move_column(driver.driver_id)
            rolled = outcome.rolling(ROLLING_MONTHS).corr(group[column]).to_numpy(dtype=float)
            for month_end, value in zip(month_ends, rolled):
                if np.isnan(value):
                    continue
                value = float(min(1.0, max(-1.0, value)))
                rows.append(
                    {
                        "industry_code": industry_code,
                        "industry_name": industry_name,
                        "driver_id": driver.driver_id,
                        "driver_name": driver.driver_name,
                        "month_end_date": pd.Timestamp(month_end),
                        "correlation": float(value),
                        "sort_order": int(driver.sort_order),
                    }
                )
    return pd.DataFrame(rows)


def _recession_spans(months: pd.DataFrame) -> pd.DataFrame:
    """Contiguous runs of recession months inside the study window."""
    flags = (
        months[["month_end_date", "recession"]]
        .drop_duplicates("month_end_date")
        .sort_values("month_end_date")
    )
    spans: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    start = None
    previous = None
    for row in flags.itertuples(index=False):
        current = pd.Timestamp(row.month_end_date)
        is_recession = bool(row.recession)
        if is_recession:
            gap = None if previous is None else (current - previous).days
            if start is None or (gap is not None and gap > 40):
                if start is not None and previous is not None:
                    spans.append((start, previous))
                start = current
        elif start is not None and previous is not None:
            spans.append((start, previous))
            start = None
        previous = current
    if start is not None and previous is not None:
        spans.append((start, previous))
    frame = pd.DataFrame(spans, columns=["start_date", "end_date"])
    if frame.empty:
        return pd.DataFrame({"start_date": pd.Series(dtype="datetime64[ns]"), "end_date": pd.Series(dtype="datetime64[ns]")})
    return frame


def _store(
    connection: duckdb.DuckDBPyConnection,
    table: str,
    frame: pd.DataFrame,
    dates: tuple[str, ...] = (),
) -> None:
    connection.register("incoming", frame)
    columns = []
    integer_names = {
        "sort_order",
        "sort_a",
        "sort_b",
        "n_months",
        "n_drivers",
        "hac_lags",
    }
    for name in frame.columns:
        if name in dates:
            columns.append(f"{name}::date as {name}")
        elif name in integer_names:
            columns.append(f"{name}::integer as {name}")
        elif pd.api.types.is_numeric_dtype(frame[name]):
            columns.append(f"{name}::double as {name}")
        else:
            columns.append(f"{name}::varchar as {name}")
    connection.execute(
        f"create or replace table {table} as select {', '.join(columns)} from incoming"
    )
    connection.unregister("incoming")

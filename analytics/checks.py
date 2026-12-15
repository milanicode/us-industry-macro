"""Checks that run after the correlations and the regressions.

dbt checks the mart's shape. These checks cover the statistics: correlations
stay between -1 and 1, every regression keeps all ten drivers, the
standardized coefficient is the raw coefficient times the standard deviation,
and the 95% interval is 1.96 Newey-West standard errors wide.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import duckdb

from analytics.inference import Z_95
from analytics.windows import WINDOWS
from extract.catalog import DRIVERS


def months_behind(latest: date, today: date) -> int:
    return (today.year - latest.year) * 12 + (today.month - latest.month)


def freshness_problem(latest: date | None, today: date, limit: int = 3) -> str | None:
    """The latest month is missing, or more than 3 months behind the current month."""
    if latest is None:
        return "The latest month is missing, so the freshness check failed."
    if months_behind(latest, today) > limit:
        return (
            f"The latest month in the monthly mart is {latest}, "
            f"more than 3 months behind {today}. The freshness check failed."
        )
    return None


def latest_month(db_path: Path) -> date | None:
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        row = connection.execute("select max(month_end_date) from monthly_panel").fetchone()
    finally:
        connection.close()
    if row is None or row[0] is None:
        return None
    value = row[0]
    if hasattr(value, "date"):
        return value.date()
    return value


def statistics_problems(db_path: Path) -> list[str]:
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        return _problems(connection)
    finally:
        connection.close()


def _problems(connection: duckdb.DuckDBPyConnection) -> list[str]:
    problems: list[str] = []
    out_of_range = connection.execute(
        """
        select count(*) from (
            select correlation from pair_correlation
            where correlation is null or correlation < -1 or correlation > 1
            union all
            select correlation from driver_correlation
            where correlation is null or correlation < -1 or correlation > 1
            union all
            select correlation from rolling_correlation
            where correlation is null or correlation < -1 or correlation > 1
        )
        """
    ).fetchone()[0]
    if out_of_range:
        problems.append(f"{out_of_range} correlations are outside -1 to 1, or missing.")

    expected_windows = {window.window_id for window in WINDOWS}
    found = {
        row[0]
        for row in connection.execute("select distinct window_id from regression_fit").fetchall()
    }
    if found != expected_windows:
        problems.append(f"Regressions are missing a window. Found {sorted(found)}.")

    fits = connection.execute(
        """
        select window_id, count(*) as industries, min(n_drivers), max(n_drivers), min(hac_lags)
        from regression_fit
        group by window_id
        """
    ).fetchall()
    for window_id, industries, low, high, lags in fits:
        if industries != 12 or low != 10 or high != 10 or lags < 1:
            problems.append(
                f"{window_id} should have 12 industries, 10 drivers, and a Newey-West lag "
                f"(found {industries} industries, drivers {low} to {high}, lag {lags})."
            )

    link_counts = connection.execute(
        """
        select industry_code, window_id, count(*) as n
        from coefficient
        group by industry_code, window_id
        having count(*) <> 10
        """
    ).fetchall()
    if link_counts:
        problems.append("A regression does not have one coefficient for each of the ten drivers.")

    driver_ids = {
        row[0] for row in connection.execute("select distinct driver_id from coefficient").fetchall()
    }
    expected_ids = {driver.driver_id for driver in DRIVERS}
    if driver_ids != expected_ids:
        problems.append("The coefficients are not the ten drivers.")

    scaled = connection.execute(
        f"""
        select count(*)
        from coefficient
        where abs(beta_sd - beta_raw * typical_move) > 1e-6
           or abs((ci_high - ci_low) / 2.0 - {Z_95} * hac_se_sd) > 1e-6
           or ci_low > beta_sd
           or ci_high < beta_sd
           or hac_se_sd <= 0
           or typical_move <= 0
           or beta_sd is null
        """
    ).fetchone()[0]
    if scaled:
        problems.append(
            f"{scaled} coefficients are not a one-standard-deviation move with a 95% HAC interval."
        )

    vif_counts = connection.execute(
        """
        select window_id, count(*) as n, min(vif)
        from driver_vif
        group by window_id
        """
    ).fetchall()
    if len(vif_counts) != 2:
        problems.append("Variance inflation factors are missing a window.")
    for window_id, count, low in vif_counts:
        if count != 10 or low < 1:
            problems.append(f"{window_id} should have 10 variance inflation factors of at least 1.")

    adjusted = connection.execute(
        """
        select count(*)
        from regression_fit
        where r_squared_adj is null
           or r_squared_adj > r_squared + 1e-6
        """
    ).fetchone()[0]
    if adjusted:
        problems.append(f"{adjusted} regressions are missing an adjusted R² at or below R².")

    findings = connection.execute("select count(*) from finding").fetchone()[0]
    if findings < 4 or findings > 6:
        problems.append(f"The overview should have 4 to 6 findings, and it has {findings}.")

    spans = connection.execute("select count(*) from recession_span").fetchone()[0]
    if spans < 1:
        problems.append("The rolling chart has no recession span to shade.")
    return problems

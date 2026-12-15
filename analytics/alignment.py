"""A release-month check for inflation and unemployment.

The main tables keep the economic month: January's consumer price index
describes January and stays with January's excess returns, even though the
index is published in February. Unemployment is treated the same way.

This check moves those two series forward one month, onto the release month,
and compares the correlations. The main panel is left unchanged.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from analytics.narrative import tidy

SHIFTED = ("inflation_move", "unemployment_move")
LABELS = {
    "inflation_move": "inflation",
    "unemployment_move": "unemployment",
}


def release_month_panel(panel: pd.DataFrame) -> pd.DataFrame:
    """Pair each month's excess return with the inflation and unemployment prints released that month.

    The January print is released in February, so February's row receives
    January's move. The first month of each industry drops out, because it
    has no prior print to release.
    """
    shifted = panel.sort_values(["industry_code", "month_end_date"]).copy()
    for column in SHIFTED:
        shifted[column] = shifted.groupby("industry_code", sort=False)[column].shift(1)
    return shifted.dropna(subset=list(SHIFTED)).reset_index(drop=True)


def alignment_sentence(panel: pd.DataFrame) -> str:
    """One sentence on how far the release-month correlations move."""
    shifted = release_month_panel(panel)
    n_main = int(panel["month_end_date"].nunique())
    n_shift = int(shifted["month_end_date"].nunique())
    changes: list[dict] = []
    for column, label in LABELS.items():
        for industry_code, group in panel.groupby("industry_code", sort=False):
            released = shifted.loc[shifted["industry_code"] == industry_code]
            industry_name = str(group["industry_name"].iloc[0])
            base = _correlation(
                group["excess_return"].to_numpy(dtype=float),
                group[column].to_numpy(dtype=float),
            )
            alternative = _correlation(
                released["excess_return"].to_numpy(dtype=float),
                released[column].to_numpy(dtype=float),
            )
            changes.append(
                {
                    "industry_name": industry_name,
                    "label": label,
                    "base": base,
                    "release": alternative,
                    "delta": alternative - base,
                }
            )
    if not changes:
        raise RuntimeError("The release-month check produced no correlations.")
    widest = max(changes, key=lambda row: abs(row["delta"]))
    flips = sum(1 for row in changes if row["base"] * row["release"] < 0)
    if flips == 0:
        sign_clause = f"None of the {len(changes)} inflation and unemployment correlations change sign."
    else:
        sign_clause = (
            f"{flips} of the {len(changes)} inflation and unemployment correlations change sign."
        )
    return tidy(
        f"The main tables keep inflation and unemployment on the economic month, "
        f"so January's price index stays with January's excess returns, across {n_main} months. "
        f"Shifting those two series forward one month, to the month they are released, "
        f"and recomputing the correlations on {n_shift} months changes them by at most "
        f"{abs(widest['delta']):.2f}, for {widest['industry_name']} and {widest['label']} "
        f"({widest['base']:.2f} on the economic month, {widest['release']:.2f} on the release month). "
        f"{sign_clause}"
    )


def _correlation(left: np.ndarray, right: np.ndarray) -> float:
    if len(left) < 3:
        raise ValueError("The release-month check needs at least three months.")
    value = float(np.corrcoef(left, right)[0, 1])
    return float(min(1.0, max(-1.0, value)))

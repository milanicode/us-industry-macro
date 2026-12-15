"""Sentences for the overview, the chart titles, and the README.

Every number is taken from the fitted tables. The pages query those
sentences. They do not keep a second copy of the figures in the markdown.
A standardized coefficient is percentage points of monthly excess return
per one-standard-deviation move. A variance inflation factor is mentioned
as a problem only when it is above about 5.
"""

from __future__ import annotations

import re

import pandas as pd

VIF_FLAG = 5.0


def tidy(text: str) -> str:
    """Collapse whitespace and remove the space that sometimes lands before a comma."""
    text = " ".join(text.split())
    text = re.sub(r"\s+,", ",", text)
    text = re.sub(r"\s+\.", ".", text)
    return text.strip()


def driver_phrase(name: str) -> str:
    """The driver name as it reads inside a sentence."""
    text = name[:1].lower() + name[1:]
    if text.startswith(("long-term", "short-term", "corporate", "dollar")):
        return f"the {text}"
    return text


def points(value: float) -> str:
    """Monthly excess return, in percentage points, for a one-standard-deviation move."""
    return f"{value * 100:.1f} percentage points"


def study_window_sentence(start, end, n_months: int) -> str:
    start_label = start.strftime("%B %Y") if hasattr(start, "strftime") else str(start)
    end_label = end.strftime("%B %Y") if hasattr(end, "strftime") else str(end)
    return tidy(
        f"The study runs from {start_label} through {end_label}, {int(n_months)} complete months."
    )


def build_findings(
    pair: pd.DataFrame,
    coefficient: pd.DataFrame,
    fit: pd.DataFrame,
    vif: pd.DataFrame,
) -> pd.DataFrame:
    """Four to six findings from the fitted tables.

    The first findings use every complete month. The since-March-2022
    comparison is one of those findings, and it carries both month counts,
    so it is not a headline built only on the short window.
    """
    all_pair = pair.loc[pair["window_id"] == "all_years"]
    all_coef = coefficient.loc[coefficient["window_id"] == "all_years"]
    all_fit = fit.loc[fit["window_id"] == "all_years"]
    all_vif = vif.loc[vif["window_id"] == "all_years"]
    later_pair = pair.loc[pair["window_id"] == "since_2022_hikes"]
    n_all = _months(fit, "all_years")
    n_since = _months(fit, "since_2022_hikes")

    oil = _lookup(all_pair, all_coef, "oil")
    oil_sentence = tidy(
        f"{oil['industry_name']} is the industry whose monthly excess return moves most with oil. "
        f"Over {n_all} months the correlation is {oil['correlation']:.2f}, and a one-standard-deviation "
        f"oil move lines up with {points(oil['beta_sd'])} of monthly excess return "
        f"(95 percent Newey-West interval {points(oil['ci_low'])} to {points(oil['ci_high'])})."
    )

    fear_pairs = all_pair.loc[all_pair["driver_id"] == "fear"]
    n_negative = int((fear_pairs["correlation"] < 0).sum())
    if n_negative == 12:
        fear_count = "All twelve industries have a negative correlation with the VIX"
    else:
        fear_count = f"{n_negative} of the twelve industries have a negative correlation with the VIX"
    fear = _sharpest(all_coef.loc[all_coef["driver_id"] == "fear"])
    fear_corr = fear_pairs.loc[fear_pairs["correlation"].idxmin()]
    fear_sentence = tidy(
        f"A rise in market fear pulls industry excess returns down. "
        f"{fear_count} over {n_all} months, "
        f"and the strongest of those correlations is {float(fear_corr['correlation']):.2f} for "
        f"{fear_corr['industry_name']}. Holding the other drivers in the regression, a one-standard-deviation "
        f"rise in the VIX lines up with {points(float(fear['beta_sd']))} of monthly excess return for "
        f"{fear['industry_name']} "
        f"(95 percent Newey-West interval {points(float(fear['ci_low']))} to {points(float(fear['ci_high']))})."
    )

    rates_sentence = _rates_sentence(all_pair, all_coef, n_all)
    changed = _largest_change(all_pair, later_pair)
    change_sentence = tidy(
        f"The largest change since March 2022 is the correlation between {changed['industry_name']} and "
        f"{driver_phrase(str(changed['driver_name']))}, which is {float(changed['correlation_since']):.2f} "
        f"over {n_since} months, compared with {float(changed['correlation_all']):.2f} over all {n_all} months. "
        f"The shorter window is a rough estimate, and its intervals are wide."
    )

    best_fit = all_fit.loc[all_fit["r_squared"].idxmax()]
    fit_sentence = tidy(
        f"{best_fit['industry_name']} has the highest share of monthly excess-return variation lined up "
        f"with the ten drivers. R² is {float(best_fit['r_squared']):.2f} and adjusted R² is "
        f"{float(best_fit['r_squared_adj']):.2f}, over {n_all} months."
    )

    rows = [
        _row(1, "oil", "Oil", float(oil["correlation"]), "num2", oil_sentence),
        _row(2, "fear", "Market fear", float(fear["beta_sd"]), "num1", fear_sentence),
        _row(3, "rates", "Interest rates", _rate_value(all_pair), "num2", rates_sentence),
        _row(
            4,
            "since_2022",
            "Since March 2022",
            float(changed["correlation_since"]),
            "num2",
            change_sentence,
        ),
        _row(5, "fit", "Fit", float(best_fit["r_squared"]), "num2", fit_sentence),
    ]
    worst_vif = all_vif.loc[all_vif["vif"].idxmax()]
    if float(worst_vif["vif"]) > VIF_FLAG:
        rows.append(
            _row(
                6,
                "vif",
                "Collinearity",
                float(worst_vif["vif"]),
                "num1",
                tidy(
                    f"The variance inflation factor on {driver_phrase(str(worst_vif['driver_name']))} "
                    f"is {float(worst_vif['vif']):.1f}, above 5, so that coefficient is hard to separate "
                    f"from the other drivers over {n_all} months."
                ),
            )
        )
    return pd.DataFrame(rows)


def build_chart_copy(
    pair: pd.DataFrame,
    vif: pd.DataFrame,
    fit: pd.DataFrame,
) -> pd.DataFrame:
    """Titles and captions for the heatmaps, with the month count in each window."""
    rows: list[dict] = []
    windows = (
        ("all_years", "every complete month"),
        ("since_2022_hikes", "the months since March 2022"),
    )
    for window_id, window_phrase in windows:
        window_pair = pair.loc[pair["window_id"] == window_id]
        positive = window_pair.loc[window_pair["correlation"].idxmax()]
        negative = window_pair.loc[window_pair["correlation"].idxmin()]
        n_months = _months(fit, window_id)
        rough = ""
        if window_id == "since_2022_hikes":
            rough = " These estimates are rough, and the intervals are wide, because the window is short."
        rows.append(
            {
                "chart_id": "heatmap",
                "window_id": window_id,
                "title": tidy(
                    f"{positive['industry_name']} and {driver_phrase(str(positive['driver_name']))} "
                    f"have the strongest positive correlation, {float(positive['correlation']):.2f}, "
                    f"over {n_months} months."
                ),
                "caption": tidy(
                    f"Each cell is the correlation between that industry's excess return and that driver's "
                    f"monthly move over {window_phrase}, {n_months} months in this window. "
                    f"The color scale has no units, runs from −1 to +1, and is centered on zero. "
                    f"The strongest negative correlation is {negative['industry_name']} and "
                    f"{driver_phrase(str(negative['driver_name']))}, at {float(negative['correlation']):.2f}."
                    f"{rough}"
                ),
            }
        )
        window_vif = vif.loc[vif["window_id"] == window_id]
        top_vif = window_vif.loc[window_vif["vif"].idxmax()]
        vif_value = float(top_vif["vif"])
        if vif_value > VIF_FLAG:
            title = tidy(
                f"{top_vif['driver_name']} has a variance inflation factor of {vif_value:.1f}, "
                f"above 5, over {n_months} months, so its coefficient is hard to separate from the other drivers."
            )
        else:
            title = tidy(
                f"The highest variance inflation factor is {vif_value:.1f}, on {top_vif['driver_name']}, "
                f"over {n_months} months, which is below 5 and is not treated as a problem."
            )
        rows.append(
            {
                "chart_id": "drivers",
                "window_id": window_id,
                "title": title,
                "caption": tidy(
                    "The grid is the correlation among the ten monthly moves, on the same −1 to +1 scale, "
                    f"over {n_months} months. A cell near 1 means those drivers rose in the same months, "
                    "so ordinary least squares cannot cleanly split the credit between them. "
                    "A variance inflation factor above about 5 means the driver is predictable from the other nine, "
                    "and that is the level at which its coefficient becomes hard to separate."
                    f"{rough}"
                ),
            }
        )
    return pd.DataFrame(rows)


def _months(fit: pd.DataFrame, window_id: str) -> int:
    return int(fit.loc[fit["window_id"] == window_id, "n_months"].iloc[0])


def _lookup(pair: pd.DataFrame, coefficient: pd.DataFrame, driver_id: str) -> pd.Series:
    rows = pair.loc[pair["driver_id"] == driver_id]
    chosen = rows.loc[rows["correlation"].abs().idxmax()]
    coef = coefficient.loc[
        (coefficient["industry_code"] == chosen["industry_code"])
        & (coefficient["driver_id"] == driver_id)
    ].iloc[0]
    return pd.Series({**chosen.to_dict(), **{
        "beta_sd": float(coef["beta_sd"]),
        "ci_low": float(coef["ci_low"]),
        "ci_high": float(coef["ci_high"]),
    }})


def _sharpest(coefficient: pd.DataFrame) -> pd.Series:
    ranked = coefficient.assign(magnitude=coefficient["beta_sd"].abs()).sort_values(
        "magnitude", ascending=False
    )
    return ranked.iloc[0]


def _rates_sentence(pair: pd.DataFrame, coefficient: pd.DataFrame, n_months: int) -> str:
    def cell(industry_code: str, driver_id: str) -> tuple[pd.Series, pd.Series]:
        corr = pair.loc[
            (pair["industry_code"] == industry_code) & (pair["driver_id"] == driver_id)
        ].iloc[0]
        coef = coefficient.loc[
            (coefficient["industry_code"] == industry_code) & (coefficient["driver_id"] == driver_id)
        ].iloc[0]
        return corr, coef

    utils_long, utils_long_coef = cell("Utils", "long_rate")
    utils_short, _utils_short_coef = cell("Utils", "short_rate")
    money_long, _money_long_coef = cell("Money", "long_rate")
    money_short, money_short_coef = cell("Money", "short_rate")
    return tidy(
        f"Utilities and finance do not answer interest rates in the same way. "
        f"Over {n_months} months, utilities have a correlation of {float(utils_long['correlation']):.2f} "
        f"with the long-term rate and {float(utils_short['correlation']):.2f} with the short-term rate. "
        f"Finance has a correlation of {float(money_long['correlation']):.2f} with the long-term rate and "
        f"{float(money_short['correlation']):.2f} with the short-term rate. "
        f"In the regression, a one-standard-deviation rise in the long-term rate lines up with "
        f"{points(float(utils_long_coef['beta_sd']))} of monthly excess return for utilities, and a "
        f"one-standard-deviation rise in the short-term rate lines up with "
        f"{points(float(money_short_coef['beta_sd']))} of monthly excess return for finance."
    )


def _rate_value(pair: pd.DataFrame) -> float:
    row = pair.loc[(pair["industry_code"] == "Utils") & (pair["driver_id"] == "long_rate")]
    return float(row["correlation"].iloc[0])


def _largest_change(all_pair: pd.DataFrame, later_pair: pd.DataFrame) -> pd.Series:
    merged = all_pair.merge(
        later_pair,
        on=["industry_code", "driver_id"],
        suffixes=("_all", "_since"),
    )
    merged["shift"] = merged["correlation_since"] - merged["correlation_all"]
    row = merged.loc[merged["shift"].abs().idxmax()]
    return pd.Series(
        {
            "industry_name": row["industry_name_all"],
            "driver_name": row["driver_name_all"],
            "correlation_all": float(row["correlation_all"]),
            "correlation_since": float(row["correlation_since"]),
        }
    )


def _row(
    sort_order: int,
    finding_id: str,
    label: str,
    value: float,
    value_format: str,
    sentence: str,
) -> dict:
    return {
        "finding_id": finding_id,
        "sort_order": sort_order,
        "label": label,
        "value": value,
        "value_format": value_format,
        "sentence": sentence,
    }

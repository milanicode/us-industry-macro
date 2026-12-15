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


def tenths(value: float) -> str:
    """One decimal of a coefficient that the sentence will call percentage points once."""
    return f"{value * 100:.1f}"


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

    Every card uses the full study window. None is the fit of one industry,
    and none is a result from the months since March 2022.
    """
    all_pair = pair.loc[pair["window_id"] == "all_years"]
    all_coef = coefficient.loc[coefficient["window_id"] == "all_years"]
    all_vif = vif.loc[vif["window_id"] == "all_years"]
    n_all = _months(fit, "all_years")

    oil, oil_leads = _named_link(all_pair, all_coef, "oil")
    oil_verb = "moves most with" if oil_leads else "moves with"
    oil_sentence = tidy(
        f"{oil['industry_name']} {oil_verb} oil: correlation {oil['correlation']:.2f} over {n_all} months. "
        f"A one-standard-deviation oil move lines up with {tenths(oil['beta_sd'])} percentage points "
        f"of monthly excess return (95 percent Newey-West interval {tenths(oil['ci_low'])} to {tenths(oil['ci_high'])})."
    )

    fear_pairs = all_pair.loc[all_pair["driver_id"] == "fear"]
    n_negative = int((fear_pairs["correlation"] < 0).sum())
    n_industries = int(fear_pairs["industry_code"].nunique())
    if n_negative == n_industries == 12:
        fear_count = "All twelve industries have a negative correlation with the VIX"
    elif n_negative == n_industries:
        fear_count = f"All {n_industries} industries have a negative correlation with the VIX"
    else:
        fear_count = (
            f"{n_negative} of the {n_industries} industries have a negative correlation with the VIX"
        )
    fear_all = _sharpest(all_coef.loc[all_coef["driver_id"] == "fear"])
    fear = _sharpest(all_coef.loc[(all_coef["driver_id"] == "fear") & (all_coef["industry_code"] != "Other")])
    fear_link = (
        "The sharpest controlled link"
        if fear["industry_code"] == fear_all["industry_code"]
        else "One controlled link"
    )
    fear_sentence = tidy(
        f"{fear_count} over {n_all} months. "
        f"{fear_link} is {fear['industry_name']}, at {tenths(float(fear['beta_sd']))} "
        f"percentage points of monthly excess return per one-standard-deviation rise "
        f"(95 percent Newey-West interval {tenths(float(fear['ci_low']))} to {tenths(float(fear['ci_high']))})."
    )

    dollar, dollar_leads = _named_link(all_pair, all_coef, "dollar")
    dollar_verb = "moves most against" if dollar_leads else "moves against"
    dollar_sentence = tidy(
        f"{dollar['industry_name']} {dollar_verb} the dollar: correlation {dollar['correlation']:.2f} "
        f"over {n_all} months. A one-standard-deviation rise lines up with {tenths(dollar['beta_sd'])} "
        f"percentage points of monthly excess return "
        f"(95 percent Newey-West interval {tenths(dollar['ci_low'])} to {tenths(dollar['ci_high'])})."
    )

    credit_pair = all_pair.loc[all_pair["driver_id"] == "credit"]
    credit_top = credit_pair.loc[credit_pair["correlation"].abs().idxmax()]
    credit_named = credit_pair.loc[credit_pair["industry_code"] != "Other"]
    credit_shown = credit_named.loc[credit_named["correlation"].abs().idxmax()]
    credit_verb = "moves most with" if credit_shown["industry_code"] == credit_top["industry_code"] else "moves with"
    credit_coef_all = _sharpest(all_coef.loc[all_coef["driver_id"] == "credit"])
    credit_coef = _sharpest(
        all_coef.loc[(all_coef["driver_id"] == "credit") & (all_coef["industry_code"] != "Other")]
    )
    credit_link = (
        "The sharpest controlled link"
        if credit_coef["industry_code"] == credit_coef_all["industry_code"]
        else "One controlled link"
    )
    credit_sentence = tidy(
        f"{credit_shown['industry_name']} {credit_verb} the corporate borrowing premium: "
        f"correlation {float(credit_shown['correlation']):.2f} over {n_all} months. "
        f"{credit_link} is {credit_coef['industry_name']}, at {tenths(float(credit_coef['beta_sd']))} "
        f"percentage points of monthly excess return per one-standard-deviation rise "
        f"(95 percent Newey-West interval {tenths(float(credit_coef['ci_low']))} to {tenths(float(credit_coef['ci_high']))})."
    )

    rows = [
        _row(1, "oil", "Oil", float(oil["correlation"]), "num2", oil_sentence),
        _row(2, "fear", "Market fear", float(fear["beta_sd"]), "num1", fear_sentence),
        _row(3, "rates", "Interest rates", _rate_value(all_pair), "num2", _rates_sentence(all_pair, all_coef, n_all)),
        _row(4, "dollar", "Dollar", float(dollar["correlation"]), "num2", dollar_sentence),
        _row(5, "credit", "Credit", float(credit_coef["beta_sd"]), "num1", credit_sentence),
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
        f"Over {n_months} months, utilities correlate {float(utils_long['correlation']):.2f} with the long-term rate "
        f"and {float(utils_short['correlation']):.2f} with the short-term rate; finance correlates "
        f"{float(money_long['correlation']):.2f} and {float(money_short['correlation']):.2f}. "
        f"A one-standard-deviation rise lines up with {tenths(float(utils_long_coef['beta_sd']))} percentage points "
        f"of monthly excess return for utilities on the long-term rate, and "
        f"{tenths(float(money_short_coef['beta_sd']))} for finance on the short-term rate."
    )


def _rate_value(pair: pd.DataFrame) -> float:
    row = pair.loc[(pair["industry_code"] == "Utils") & (pair["driver_id"] == "long_rate")]
    return float(row["correlation"].iloc[0])


def _named_link(
    pair: pd.DataFrame, coefficient: pd.DataFrame, driver_id: str
) -> tuple[pd.Series, bool]:
    """The strongest named industry for one driver, and whether it leads every industry."""
    overall = _lookup(pair, coefficient, driver_id)
    named_pair = pair.loc[pair["industry_code"] != "Other"]
    named = _lookup(named_pair, coefficient, driver_id)
    return named, named["industry_code"] == overall["industry_code"]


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

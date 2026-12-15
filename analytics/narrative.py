"""Sentences for the overview, the chart titles, and the README.

Every number is taken from the fitted tables. The pages query those
sentences. They do not keep a second copy of the figures in the markdown.

A finding sentence has two parts joined by ``||``: what the data shows,
then what it means for a business. The direction of the business line
follows the sign of the result. A standardized coefficient is percentage
points of monthly excess return per one-standard-deviation move, and the
phrase "percentage points" is used once in each finding. A variance
inflation factor is mentioned as a problem only when it is above about 5.
"""

from __future__ import annotations

import re

import pandas as pd

VIF_FLAG = 5.0
PARTS = "||"


def tidy(text: str) -> str:
    """Collapse whitespace and remove a space before punctuation."""
    text = " ".join(text.split())
    text = re.sub(r"\s+([.,)%])", r"\1", text)
    return text.strip()


def card(data: str, business: str) -> str:
    """Join the evidence and the business meaning so a page can split them."""
    return f"{tidy(data)}{PARTS}{tidy(business)}"


def driver_phrase(name: str) -> str:
    """The driver name as it reads inside a sentence."""
    text = name[:1].lower() + name[1:]
    if text.startswith(("long-term", "short-term", "corporate", "dollar")):
        return f"the {text}"
    return text


def industry_phrase(name: str) -> str:
    """The industry name as it reads inside a sentence."""
    return name[:1].lower() + name[1:]


def stand_out(name: str) -> str:
    """Agreement for an industry name used as the subject."""
    verb = "stand" if name.endswith("s") else "stands"
    return f"{name} {verb} out"


def tenths(value: float) -> str:
    """One decimal of a coefficient that the sentence will call percentage points once."""
    return f"{value * 100:.1f}"


def than_usual(beta: float) -> str:
    """The controlled link in plain words. The phrase 'percentage points' appears once."""
    points = tenths(abs(float(beta)))
    if float(beta) > 0:
        return f"{points} percentage points higher than usual"
    if float(beta) < 0:
        return f"{points} percentage points lower than usual"
    return f"{points} percentage points, and about unchanged"


def study_window_sentence(start, end, n_months: int) -> str:
    start_label = start.strftime("%B %Y") if hasattr(start, "strftime") else str(start)
    end_label = end.strftime("%B %Y") if hasattr(end, "strftime") else str(end)
    return tidy(
        f"The study covers {start_label} through {end_label}, {int(n_months)} complete months."
    )


def build_findings(
    pair: pd.DataFrame,
    coefficient: pd.DataFrame,
    fit: pd.DataFrame,
    vif: pd.DataFrame,
) -> pd.DataFrame:
    """Four to six findings from the fitted tables.

    Every card uses the full study window. None is the fit of one industry,
    and none is a result from the months since March 2022. The residual
    group is never the headline.
    """
    all_pair = pair.loc[pair["window_id"] == "all_years"]
    all_coef = coefficient.loc[coefficient["window_id"] == "all_years"]
    all_vif = vif.loc[vif["window_id"] == "all_years"]
    n_all = _months(fit, "all_years")

    oil, _oil_leads = _named_link(all_pair, all_coef, "oil")
    oil_label, oil_sentence = _oil_copy(oil, n_all)

    fear_pairs = all_pair.loc[all_pair["driver_id"] == "fear"]
    n_negative = int((fear_pairs["correlation"] < 0).sum())
    n_industries = int(fear_pairs["industry_code"].nunique())
    fear = _sharpest(all_coef.loc[(all_coef["driver_id"] == "fear") & (all_coef["industry_code"] != "Other")])
    fear_label, fear_sentence = _fear_copy(fear, n_negative, n_industries, n_all)

    dollar, _dollar_leads = _named_link(all_pair, all_coef, "dollar")
    dollar_label, dollar_sentence = _dollar_copy(all_pair, dollar, n_all)

    credit_pair = all_pair.loc[all_pair["driver_id"] == "credit"]
    credit_named = credit_pair.loc[credit_pair["industry_code"] != "Other"]
    credit_shown = credit_named.loc[credit_named["correlation"].abs().idxmax()]
    credit_coef = _sharpest(
        all_coef.loc[(all_coef["driver_id"] == "credit") & (all_coef["industry_code"] != "Other")]
    )
    credit_label, credit_sentence = _credit_copy(credit_shown, credit_coef, n_all)

    rows = [
        _row(1, "oil", oil_label, float(oil["correlation"]), "num2", oil_sentence),
        _row(2, "fear", fear_label, float(fear["beta_sd"]), "num1", fear_sentence),
        _row(3, "rates", _rates_label(all_pair, all_coef), _rate_value(all_pair), "num2", _rates_sentence(all_pair, all_coef, n_all)),
        _row(4, "dollar", dollar_label, float(dollar["correlation"]), "num2", dollar_sentence),
        _row(5, "credit", credit_label, float(credit_coef["beta_sd"]), "num1", credit_sentence),
    ]
    worst_vif = all_vif.loc[all_vif["vif"].idxmax()]
    if float(worst_vif["vif"]) > VIF_FLAG:
        rows.append(
            _row(
                6,
                "vif",
                "One driver is too tangled with the others to separate",
                float(worst_vif["vif"]),
                "num1",
                card(
                    f"The variance inflation factor on {driver_phrase(str(worst_vif['driver_name']))} "
                    f"is {float(worst_vif['vif']):.2f}, above 5, over {n_all} months.",
                    "Treat that coefficient as shared with the other drivers, not as a clean separate effect.",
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
        n_months = _months(fit, window_id)
        rows.append(_heatmap_copy(window_pair, window_id, window_phrase, n_months))
        rows.append(_drivers_copy(vif.loc[vif["window_id"] == window_id], window_id, n_months))
    return pd.DataFrame(rows)


def _heatmap_copy(
    window_pair: pd.DataFrame,
    window_id: str,
    window_phrase: str,
    n_months: int,
) -> dict:
    """Lead with the strongest named pair. Name the residual group only as a cell."""
    named = window_pair.loc[window_pair["industry_code"] != "Other"]
    pool = named if not named.empty else window_pair
    positive = pool.loc[pool["correlation"].idxmax()]
    negative = window_pair.loc[window_pair["correlation"].idxmin()]
    corr = float(positive["correlation"])
    pair_label = f"{positive['industry_name']} and {driver_phrase(str(positive['driver_name']))}"
    if corr >= 0:
        title = (
            f"The strongest positive link is {pair_label}: "
            f"correlation {corr:.2f} over {n_months} months."
        )
        lead = f"The strongest positive link is {pair_label}, at {corr:.2f}, over {n_months} months"
    else:
        title = (
            f"No named pair is positive. The least negative link is {pair_label}: "
            f"correlation {corr:.2f} over {n_months} months."
        )
        lead = f"The least negative named link is {pair_label}, at {corr:.2f}, over {n_months} months"
    if window_id == "since_2022_hikes":
        lead += ", and this short window is rough"
    neg_name = str(negative["industry_name"])
    neg_bit = (
        f"The most negative cell is {neg_name} and {driver_phrase(str(negative['driver_name']))}, "
        f"at {float(negative['correlation']):.2f}"
    )
    if neg_name == "Other":
        neg_bit += ", and that residual group is not a finding"
    return {
        "chart_id": "heatmap",
        "window_id": window_id,
        "title": tidy(title),
        "caption": tidy(
            f"{lead}. "
            "Each cell is a correlation from −1 to +1, centered on zero, so blue and orange are opposite signs. "
            f"{neg_bit}."
        ),
    }


def _drivers_copy(window_vif: pd.DataFrame, window_id: str, n_months: int) -> dict:
    top_vif = window_vif.loc[window_vif["vif"].idxmax()]
    vif_value = float(top_vif["vif"])
    name = driver_phrase(str(top_vif["driver_name"]))
    if vif_value > VIF_FLAG:
        title = (
            f"{name[:1].upper()}{name[1:]} is hard to separate from the other drivers: "
            f"its variance inflation factor is {vif_value:.2f}, above 5, over {n_months} months."
        )
        lead = (
            f"One driver is tangled with the others over {n_months} months, "
            "and these estimates are rough because the window is short"
            if window_id == "since_2022_hikes"
            else f"One driver is tangled with the others over {n_months} months"
        )
    else:
        title = (
            f"The drivers are not too tangled to separate: the highest variance inflation factor "
            f"is {vif_value:.2f}, on {name}, over {n_months} months, which is below 5 and is not a problem."
        )
        lead = (
            f"The drivers overlap over {n_months} months, and these estimates are rough because the window is short"
            if window_id == "since_2022_hikes"
            else f"The drivers overlap over {n_months} months, but not enough to break the regression"
        )
    return {
        "chart_id": "drivers",
        "window_id": window_id,
        "title": tidy(title),
        "caption": tidy(
            f"{lead}. "
            "A cell near 1 on the grid means those drivers rose together, so the regression cannot cleanly split them. "
            "A variance inflation factor above about 5 is when a coefficient becomes hard to separate."
        ),
    }


def _count_word(n: int) -> str:
    words = {
        12: "twelve",
        11: "eleven",
        10: "ten",
    }
    return words.get(int(n), str(int(n)))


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
        "typical_move": float(coef["typical_move"]),
    }})


def _sharpest(coefficient: pd.DataFrame) -> pd.Series:
    ranked = coefficient.assign(magnitude=coefficient["beta_sd"].abs()).sort_values(
        "magnitude", ascending=False
    )
    return ranked.iloc[0]


def _oil_typical(move: float) -> str:
    """The usual oil move, in words, from the table. Do not invent 12%."""
    pct = float(move) * 100
    shown = f"{pct:.1f}%"
    if 11.0 <= pct <= 13.0:
        return f"about 12% ({shown} of the oil price)"
    return f"{shown} of the oil price"


def _oil_copy(oil: pd.Series, n_months: int) -> tuple[str, str]:
    corr = float(oil["correlation"])
    beta = float(oil["beta_sd"])
    name = str(oil["industry_name"])
    together = "rose in the same months" if corr > 0 else "moved in opposite directions"
    data = (
        f"Over {n_months} months the correlation is {corr:.2f}, which means "
        f"{industry_phrase(name)} and oil usually {together}. "
        f"In a month when oil moves by a typical amount, {_oil_typical(float(oil['typical_move']))}, "
        f"the excess return is {than_usual(beta)} "
        f"(a range of {tenths(float(oil['ci_low']))} to {tenths(float(oil['ci_high']))})."
    )
    if str(oil["industry_code"]) == "Enrgy" and corr > 0 and beta > 0:
        label = "Energy stocks behave largely like a bet on oil"
        business = (
            "A likely reason is that energy revenues track the oil price, "
            "so the sector is an oil exposure a firm can hedge or tilt."
        )
    elif corr > 0 and beta > 0:
        label = f"{name} moves with oil"
        business = "The two rise in the same months, so this industry behaves like an oil exposure."
    else:
        label = f"{name} moves against oil"
        business = "They move in opposite directions, so this is not a simple bet that the industry rises with oil."
    return label, card(data, business)


def _fear_copy(fear: pd.Series, n_negative: int, n_industries: int, n_months: int) -> tuple[str, str]:
    beta = float(fear["beta_sd"])
    name = str(fear["industry_name"])
    if n_negative == n_industries and n_industries > 0:
        count = (
            f"All {_count_word(n_industries)} industries moved against market fear "
            f"(the VIX) over {n_months} months"
        )
        label = "When market fear spikes, industries fall together"
    elif n_negative > n_industries / 2:
        count = f"{n_negative} of the {n_industries} industries moved against the VIX over {n_months} months"
        label = "When market fear spikes, most industries fall together"
    else:
        count = f"{n_negative} of the {n_industries} industries moved against the VIX over {n_months} months"
        label = "Market fear does not pull every industry down"
    data = (
        f"{count}. "
        f"Holding the other drivers fixed, {stand_out(industry_phrase(name))}: "
        f"the excess return is {than_usual(beta)} on a typical rise "
        f"(a range of {tenths(float(fear['ci_low']))} to {tenths(float(fear['ci_high']))})."
    )
    if beta < 0 and str(fear["industry_code"]) == "Durbl" and n_negative == n_industries:
        business = (
            "Diversification has limits in a panic, and a likely reason big-ticket goods fall hardest "
            "is that consumers postpone large purchases."
        )
    elif beta < 0 and n_negative == n_industries:
        business = (
            "Diversification has limits in a panic, because a fear spike has lined up with "
            "lower excess returns across industries."
        )
    elif beta < 0:
        business = "Where the link is negative, a fear spike has lined up with lower excess returns, so diversification can fail there."
    else:
        business = "The controlled link is not negative, so this window does not show fear pulling that industry down."
    return label, card(data, business)


def _dollar_copy(pair: pd.DataFrame, dollar: pd.Series, n_months: int) -> tuple[str, str]:
    corr = float(dollar["correlation"])
    beta = float(dollar["beta_sd"])
    name = str(dollar["industry_name"])
    phrase = industry_phrase(name)
    verb = "move" if name.endswith("s") else "moves"
    direction = "against" if corr < 0 else "with"
    data = (
        f"{name} {verb} {direction} the dollar: correlation {corr:.2f} "
        f"over {n_months} months, and a typical rise leaves the excess return {than_usual(beta)} "
        f"(a range of {tenths(float(dollar['ci_low']))} to {tenths(float(dollar['ci_high']))})."
    )
    if corr < 0:
        label = f"A stronger dollar lines up with weaker {phrase}"
        manuf = pair.loc[(pair["industry_code"] == "Manuf") & (pair["driver_id"] == "dollar")]
        same = (
            str(dollar["industry_code"]) != "Manuf"
            and not manuf.empty
            and float(manuf["correlation"].iloc[0]) < 0
        )
        extra = " Manufacturing moves the same way." if same else ""
        business = (
            "A likely reason is that a stronger dollar makes US exports more expensive."
            + extra
            + " That is the currency exposure for an exporter and for an FP&A scenario."
        )
    else:
        label = f"A stronger dollar lines up with stronger {phrase}"
        business = "The export-cost story would predict a negative link, and this window does not show one."
    return label, card(data, business)


def _credit_copy(shown: pd.Series, coef: pd.Series, n_months: int) -> tuple[str, str]:
    corr = float(shown["correlation"])
    beta = float(coef["beta_sd"])
    shown_name = str(shown["industry_name"])
    coef_name = str(coef["industry_name"])
    if corr < 0 and beta < 0:
        if shown_name == coef_name:
            label = f"Costlier corporate borrowing hits {industry_phrase(shown_name)}"
        else:
            label = (
                f"Costlier corporate borrowing hits {industry_phrase(shown_name)} "
                f"and {industry_phrase(coef_name)}"
            )
        business = (
            "A likely reason is that when credit gets more expensive, "
            "capital-intensive and credit-financed businesses suffer."
        )
    elif beta < 0:
        label = f"The controlled credit link is negative for {industry_phrase(coef_name)}"
        business = "The regression lines up with weaker excess returns when borrowing gets more expensive, even where the simple correlation does not."
    else:
        label = f"Costlier corporate borrowing does not line up with weaker {industry_phrase(shown_name)}"
        business = "The credit-cycle story would predict a negative link, and the controlled result does not show one."
    if shown_name == coef_name:
        data = (
            f"{shown_name} has correlation {corr:.2f} with the corporate borrowing premium over {n_months} months, "
            f"and the controlled link leaves the excess return {than_usual(beta)} "
            f"(a range of {tenths(float(coef['ci_low']))} to {tenths(float(coef['ci_high']))})."
        )
    else:
        data = (
            f"{shown_name} has the strongest correlation with the corporate borrowing premium, "
            f"{corr:.2f} over {n_months} months. "
            f"Holding the other drivers fixed, {stand_out(industry_phrase(coef_name))}: "
            f"the excess return is {than_usual(beta)} "
            f"(a range of {tenths(float(coef['ci_low']))} to {tenths(float(coef['ci_high']))})."
        )
    return label, card(data, business)


def _rates_label(pair: pd.DataFrame, coefficient: pd.DataFrame) -> str:
    _utils_long, utils_long_coef = _cell(pair, coefficient, "Utils", "long_rate")
    _money_short, money_short_coef = _cell(pair, coefficient, "Money", "short_rate")
    utilities_fall = float(utils_long_coef["beta_sd"]) < 0
    short_clear_gain = float(money_short_coef["beta_sd"]) > 0 and float(money_short_coef["ci_low"]) > 0
    if utilities_fall and not short_clear_gain:
        return "Utilities fall when long-term rates rise, and finance does not show a clean short-rate gain"
    if utilities_fall and short_clear_gain:
        return "Utilities fall when long-term rates rise, while finance rises with the short rate"
    if short_clear_gain:
        return "Finance rises with the short rate once the other drivers are held fixed"
    return "Interest rates do not move utilities and finance in the same direction"


def _rates_sentence(pair: pd.DataFrame, coefficient: pd.DataFrame, n_months: int) -> str:
    utils_long, utils_long_coef = _cell(pair, coefficient, "Utils", "long_rate")
    utils_short, _utils_short_coef = _cell(pair, coefficient, "Utils", "short_rate")
    money_long, money_long_coef = _cell(pair, coefficient, "Money", "long_rate")
    money_short, money_short_coef = _cell(pair, coefficient, "Money", "short_rate")
    data = (
        f"Over {n_months} months utilities correlate {float(utils_long['correlation']):.2f} with the long-term rate "
        f"and {float(utils_short['correlation']):.2f} with the short-term rate. "
        f"A typical long-rate rise leaves the excess return {than_usual(float(utils_long_coef['beta_sd']))}."
    )
    long_beta = float(money_long_coef["beta_sd"])
    short_beta = float(money_short_coef["beta_sd"])
    long_clear = float(money_long_coef["ci_low"]) > 0
    short_clear = short_beta > 0 and float(money_short_coef["ci_low"]) > 0
    short_crosses = float(money_short_coef["ci_low"]) <= 0 <= float(money_short_coef["ci_high"])
    finance = (
        f"Finance correlates {float(money_long['correlation']):.2f} with the long-term rate "
        f"and {float(money_short['correlation']):.2f} with the short-term rate."
    )
    if long_beta > 0 and long_clear and not short_clear:
        middle = (
            "A lending margin is a plausible reason for the positive long-rate link, but the controlled "
            f"short-rate link is {tenths(short_beta)}"
            + (" and includes zero" if short_crosses else "")
            + ", so the data does not show banks earning more."
        )
    elif short_clear:
        middle = (
            "The controlled short-rate link is positive and its range stays above zero, "
            "so a lending margin is a plausible reason where that sign holds."
        )
    else:
        middle = (
            f"The controlled short-rate link is {tenths(short_beta)}"
            + (" and includes zero" if short_crosses else "")
            + ", so the data does not show banks earning more."
        )
    if float(utils_long_coef["beta_sd"]) < 0:
        dividends = "Higher long rates plausibly make utility dividends less attractive."
    elif float(utils_long_coef["beta_sd"]) > 0:
        dividends = "Utilities rose with long rates in this window, so they did not behave like bonds."
    else:
        dividends = "Utilities show little controlled link to the long-term rate."
    return card(data, f"{finance} {middle} {dividends}")


def _cell(pair: pd.DataFrame, coefficient: pd.DataFrame, industry_code: str, driver_id: str) -> tuple[pd.Series, pd.Series]:
    corr = pair.loc[
        (pair["industry_code"] == industry_code) & (pair["driver_id"] == driver_id)
    ].iloc[0]
    coef = coefficient.loc[
        (coefficient["industry_code"] == industry_code) & (coefficient["driver_id"] == driver_id)
    ].iloc[0]
    return corr, coef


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

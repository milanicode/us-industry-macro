"""OLS coefficients with Newey-West standard errors, and variance inflation factors.

Ordinary least squares (OLS) fits one line for an industry's excess return
on all ten monthly moves together. The coefficient on a driver is the slope
when the other nine stay in the regression. Newey-West heteroskedasticity
and autocorrelation consistent (HAC) standard errors allow the residuals to
be correlated with their own past and to change variance. A variance
inflation factor (VIF) rises when a driver is predictable from the other nine.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

# Normal approximation used for a 95% interval from a HAC standard error.
Z_95 = 1.96


def newey_west_lags(n_obs: int) -> int:
    """Lag length for the Newey-West estimator.

    The rule of thumb is the floor of 4 times (T / 100) to the power 2/9.
    The lag is at least 1 and stays below the number of months.
    """
    if n_obs < 8:
        raise ValueError("A HAC regression needs at least eight months.")
    rule = int(math.floor(4 * (n_obs / 100) ** (2 / 9)))
    return max(1, min(rule, n_obs - 2))


def fit_ols_hac(frame: pd.DataFrame, move_columns: list[str]):
    """OLS of excess return on all ten moves, with Newey-West standard errors.

    Rows must already be in month order. The intercept is included. Held
    still, for the other drivers, means they stay in the regression. It is
    not a claim that those months paused, and not a claim of cause.
    """
    ordered = frame.sort_values("month_end_date")
    outcome = ordered["excess_return"].astype(float)
    design = sm.add_constant(ordered[move_columns].astype(float), has_constant="add")
    lags = newey_west_lags(len(ordered))
    fitted = sm.OLS(outcome, design).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": lags, "use_correction": True},
    )
    if set(move_columns) - set(fitted.params.index):
        raise RuntimeError("The regression did not keep all ten drivers.")
    return fitted, lags


def standardized_interval(raw_coef: float, raw_se: float, typical_move: float) -> tuple[float, float, float, float]:
    """Scale a coefficient and its HAC standard error to a one-standard-deviation move.

    The interval is the scaled coefficient plus or minus 1.96 HAC standard errors.
    """
    if typical_move <= 0:
        raise ValueError("A standardized coefficient needs a positive standard deviation.")
    beta_sd = raw_coef * typical_move
    se_sd = raw_se * typical_move
    return beta_sd, se_sd, beta_sd - Z_95 * se_sd, beta_sd + Z_95 * se_sd


def variance_inflation_factors(frame: pd.DataFrame, move_columns: list[str]) -> dict[str, float]:
    """VIF for each driver. The frame is one row per month, not one row per industry."""
    design = sm.add_constant(frame[move_columns].astype(float), has_constant="add")
    values = np.asarray(design, dtype=float)
    factors: dict[str, float] = {}
    for index, name in enumerate(design.columns):
        if name == "const":
            continue
        factors[name] = float(variance_inflation_factor(values, index))
    return factors

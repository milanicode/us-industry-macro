"""Percent change, a difference in levels, and the one-standard-deviation scaling.

dbt writes the monthly moves. The statistics step scales an OLS coefficient
to a one-standard-deviation move in that driver.
"""


def percent_change(current: float, previous: float) -> float:
    """Percent change is (this month - last month) / last month.

    Used for oil, copper, gold, the dollar, and inflation.
    A result of 0.08 means an 8 percent rise.
    """
    if previous == 0:
        raise ZeroDivisionError("A percent change needs a previous level that is not zero.")
    return (current - previous) / previous


def level_change(current: float, previous: float) -> float:
    """The monthly move for a series that is already in its own units.

    Yields, the corporate borrowing premium, and unemployment are already
    in percent, so the move is a difference in percentage points. A move
    from 4.0 to 4.2 is +0.2. The VIX is an index, so the move is a change
    in points.
    """
    return current - previous


def scale_to_typical_move(raw_coefficient: float, typical_move: float) -> float:
    """The coefficient for a one-standard-deviation move.

    A typical move is the standard deviation of that driver in the window.
    Multiply the raw-unit coefficient by that size so the ten drivers can
    be compared.
    """
    return raw_coefficient * typical_move

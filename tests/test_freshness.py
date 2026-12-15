"""The freshness gate. A stale table must not replace the site."""

from datetime import date

from analytics.checks import freshness_problem, months_behind


def test_three_months_behind_is_still_fresh():
    # December is three months after September. That lag is allowed.
    assert months_behind(date(2026, 9, 30), date(2026, 12, 9)) == 3
    assert freshness_problem(date(2026, 9, 30), date(2026, 12, 9)) is None


def test_more_than_three_months_behind_stops_the_refresh():
    problem = freshness_problem(date(2026, 8, 31), date(2026, 12, 9))
    assert problem is not None
    assert "freshness" in problem


def test_a_missing_month_stops_the_refresh():
    problem = freshness_problem(None, date(2026, 12, 9))
    assert problem is not None
    assert "missing" in problem


def test_the_current_month_is_fresh():
    assert freshness_problem(date(2026, 12, 31), date(2026, 12, 9)) is None

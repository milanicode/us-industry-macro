"""The move definitions, on a few numbers a guest can check by hand."""

import pytest

from analytics.moves import level_change, percent_change, scale_to_typical_move


def test_percent_change_is_the_ratio_of_the_difference():
    assert percent_change(110, 100) == pytest.approx(0.1)
    assert percent_change(90, 100) == pytest.approx(-0.1)


def test_percent_change_needs_a_nonzero_previous_level():
    with pytest.raises(ZeroDivisionError):
        percent_change(1, 0)


def test_yield_move_is_a_difference_in_percentage_points():
    # A move from 4.0% to 4.2% is +0.2, not a percent of a percent.
    assert level_change(4.2, 4.0) == pytest.approx(0.2)
    # A move in the corporate borrowing premium from 2.0 to 2.3 is +0.3.
    assert level_change(2.3, 2.0) == pytest.approx(0.3)


def test_typical_move_link_is_the_raw_link_times_the_usual_size():
    assert scale_to_typical_move(0.20, 0.08) == pytest.approx(0.016)
    assert scale_to_typical_move(-0.5, 0.4) == pytest.approx(-0.2)

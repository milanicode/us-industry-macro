"""The two windows for the correlations and the regressions.

All years uses every complete month. Since March 2022 uses the same ten
drivers from the month the Federal Reserve started that hiking cycle.
"""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Window:
    window_id: str
    window_name: str
    start: date | None


WINDOWS: tuple[Window, ...] = (
    Window("all_years", "All years", None),
    Window("since_2022_hikes", "Since March 2022", date(2022, 3, 31)),
)

# A rolling correlation looks back this many months. There is no rolling regression.
ROLLING_MONTHS = 36

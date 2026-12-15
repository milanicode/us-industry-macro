"""The ten drivers, plus the recession label.

A driver is one of the ten forces. A monthly move is this month's value
minus a starting point in the previous month. USREC is a month label only.
It is not a driver and it is not a monthly move.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Driver:
    driver_id: str
    series_id: str
    plain_name: str
    move_kind: str
    level_rule: str
    frequency: str
    sort_order: int


# Teaching order. move_kind is "percent" or "difference".
# frequency is "daily" or "monthly". Every daily series uses month_end,
# the last observation in the month. Copper (PCOPPUSDM) and gold (IQ12260)
# stay monthly because FRED publishes only a monthly series for each.
# Unemployment and inflation are monthly prints as well.
# level_rule is "month_end" or "monthly".
DRIVERS: tuple[Driver, ...] = (
    Driver("oil", "DCOILWTICO", "Oil", "percent", "month_end", "daily", 1),
    Driver("copper", "PCOPPUSDM", "Copper", "percent", "monthly", "monthly", 2),
    Driver("fear", "VIXCLS", "Market fear", "difference", "month_end", "daily", 3),
    Driver("long_rate", "DGS10", "Long-term rate", "difference", "month_end", "daily", 4),
    Driver("short_rate", "DGS2", "Short-term rate", "difference", "month_end", "daily", 5),
    Driver("dollar", "DTWEXBGS", "Dollar", "percent", "month_end", "daily", 6),
    Driver("gold", "IQ12260", "Gold", "percent", "monthly", "monthly", 7),
    Driver("credit", "BAA10Y", "Corporate borrowing premium", "difference", "month_end", "daily", 8),
    Driver("unemployment", "UNRATE", "Unemployment", "difference", "monthly", "monthly", 9),
    Driver("inflation", "CPIAUCSL", "Inflation", "percent", "monthly", "monthly", 10),
)

RECESSION_SERIES_ID = "USREC"
DOWNLOAD_START = "2003-01-01"

INDUSTRY_CODES: tuple[str, ...] = (
    "NoDur",
    "Durbl",
    "Manuf",
    "Enrgy",
    "Chems",
    "BusEq",
    "Telcm",
    "Utils",
    "Shops",
    "Hlth",
    "Money",
    "Other",
)


def download_series_ids() -> tuple[str, ...]:
    return tuple(driver.series_id for driver in DRIVERS) + (RECESSION_SERIES_ID,)


def move_column(driver_id: str) -> str:
    return f"{driver_id}_move"

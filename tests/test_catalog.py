"""The ten drivers in the code match the drivers in the dbt models."""

from pathlib import Path

from extract.catalog import DRIVERS, RECESSION_SERIES_ID

ROOT = Path(__file__).resolve().parents[1]


def test_series_model_names_every_driver_and_the_recession_label():
    text = (ROOT / "transform" / "models" / "series.sql").read_text()
    for driver in DRIVERS:
        assert f"'{driver.series_id}'" in text
        assert f"'{driver.driver_id}'" in text
        assert driver.plain_name in text
    assert f"'{RECESSION_SERIES_ID}'" in text


def test_move_rules_name_the_same_series():
    text = (ROOT / "transform" / "models" / "driver_month.sql").read_text()
    assert "month_end" in text
    assert "monthly" in text
    assert "percent" in text
    assert "average_level" not in text
    assert "level_rule = 'average'" not in text
    assert "USREC" in text


def test_every_daily_fred_driver_uses_month_end():
    daily = [driver for driver in DRIVERS if driver.frequency == "daily"]
    assert {driver.series_id for driver in daily} == {
        "DCOILWTICO",
        "VIXCLS",
        "DGS10",
        "DGS2",
        "DTWEXBGS",
        "BAA10Y",
    }
    for driver in daily:
        assert driver.level_rule == "month_end"
    for series_id in ("PCOPPUSDM", "IQ12260"):
        driver = next(item for item in DRIVERS if item.series_id == series_id)
        assert driver.frequency == "monthly"
        assert driver.level_rule == "monthly"
    assert all(driver.level_rule != "average" for driver in DRIVERS)


def test_finished_table_has_a_column_per_driver():
    text = (ROOT / "transform" / "models" / "monthly_panel.sql").read_text()
    for driver in DRIVERS:
        assert driver.driver_id in text

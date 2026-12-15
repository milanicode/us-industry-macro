"""The download parsers, on a small file, with no network."""

from extract.catalog import DRIVERS, RECESSION_SERIES_ID, download_series_ids
from extract.fred import observations_from_response
from extract.french import parse_industry_monthly, parse_treasury_bill_monthly

INDUSTRY_FILE = """
This file is a fixture.

,Average Value Weighted Returns -- Monthly
,NoDur,Durbl
202001,1.50,-99.99
202002,2.00,3.25

,Average Equal Weighted Returns -- Monthly
,NoDur,Durbl
202001,9.99,9.99

,Average Value Weighted Returns -- Annual
,NoDur,Durbl
2020,40.00,50.00
"""

FACTORS_FILE = """
,Mkt-RF,SMB,HML,RF
202001,1.0,0.1,0.2,0.15
202002,-2.0,0.0,0.0,-99.99

 Annual Factors: January-December
,Mkt-RF,SMB,HML,RF
2020,10,1,1,2.5
"""


def test_industry_parser_keeps_the_monthly_value_weighted_block_only():
    rows = parse_industry_monthly(INDUSTRY_FILE)
    values = [row["total_return_percent"] for row in rows]
    assert values == [1.50, -99.99, 2.00, 3.25]
    assert (202001, "Durbl") in {(row["month_yyyymm"], row["industry_code"]) for row in rows}


def test_treasury_bill_parser_stops_before_the_annual_block():
    rows = parse_treasury_bill_monthly(FACTORS_FILE)
    assert [row["treasury_bill_percent"] for row in rows] == [0.15, -99.99]
    assert all(row["month_yyyymm"] > 190000 for row in rows)


def test_fred_parser_turns_the_missing_marker_into_null():
    rows = observations_from_response(
        "DGS10",
        {"observations": [{"date": "2003-01-02", "value": "4.20"}, {"date": "2003-01-03", "value": "."}]},
    )
    assert rows[0]["series_id"] == "DGS10"
    assert rows[0]["value"] == 4.20
    assert rows[1]["value"] is None


def test_download_list_is_the_ten_drivers_and_the_recession_label():
    assert [driver.series_id for driver in DRIVERS] == [
        "DCOILWTICO",
        "PCOPPUSDM",
        "VIXCLS",
        "DGS10",
        "DGS2",
        "DTWEXBGS",
        "IQ12260",
        "BAA10Y",
        "UNRATE",
        "CPIAUCSL",
    ]
    assert RECESSION_SERIES_ID == "USREC"
    assert download_series_ids()[-1] == "USREC"
    assert len(download_series_ids()) == 11


def test_extract_code_does_not_name_the_series_we_left_out():
    from pathlib import Path

    extract = Path(__file__).resolve().parents[1] / "extract"
    text = "\n".join(path.read_text() for path in extract.glob("*.py"))
    assert "BAMLH0A0HYM2" not in text
    assert "NASDAQQGLDI" not in text
    assert "GOLDAMGBD228NLBM" not in text

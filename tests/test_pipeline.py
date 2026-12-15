"""The whole shape of the study, on the small fixture, with no FRED key."""

import re
from pathlib import Path

import duckdb
import pandas as pd
import pytest

from analytics.alignment import release_month_panel
from analytics.checks import statistics_problems
from analytics.fit import fit_statistics
from analytics.moves import level_change, percent_change
from analytics.narrative import tidy
from analytics.snapshot import render_snapshot
from extract.load import load_raw
from extract.refresh import _run_dbt
from extract.study_db import STUDY_TABLES, export_study_database
from tests.fixture_study import JUNE_2020, build_fixture

ROOT = Path(__file__).resolve().parents[1]
SPACE_BEFORE_PUNCTUATION = re.compile(r"\s[.,)%]")


@pytest.fixture(scope="module")
def study_db(tmp_path_factory):
    database = tmp_path_factory.mktemp("study") / "warehouse.duckdb"
    fred, industry, treasury_bill, expected = build_fixture()
    load_raw(database, fred, industry, treasury_bill)
    _run_dbt(database)
    fit_statistics(database)
    return database, expected


def test_moves_match_the_python_definitions(study_db):
    database, expected = study_db
    connection = duckdb.connect(str(database), read_only=True)
    try:
        oil_move, long_rate_move = connection.execute(
            """
            select oil_move, long_rate_move
            from monthly_panel
            where industry_code = 'Enrgy'
              and month_end_date = date '2020-02-29'
            """
        ).fetchone()
    finally:
        connection.close()
    assert oil_move == pytest.approx(
        percent_change(expected["DCOILWTICO"][1], expected["DCOILWTICO"][0])
    )
    assert long_rate_move == pytest.approx(
        level_change(expected["DGS10"][1], expected["DGS10"][0])
    )


def test_missing_markers_and_labels(study_db):
    database, _expected = study_db
    connection = duckdb.connect(str(database), read_only=True)
    try:
        january_nodur = connection.execute(
            """
            select count(*)
            from industry_return
            where industry_code = 'NoDur'
              and month_end_date = date '2020-01-31'
            """
        ).fetchone()[0]
        june = connection.execute(
            """
            select count(*)
            from monthly_panel
            where month_end_date = date '2020-06-30'
            """
        ).fetchone()[0]
        april_recession = connection.execute(
            """
            select recession
            from monthly_panel
            where month_end_date = date '2020-04-30'
            limit 1
            """
        ).fetchone()[0]
        february_flag, march_flag = connection.execute(
            """
            select
                max(case when month_end_date = date '2022-02-28' then after_2022_hikes end),
                max(case when month_end_date = date '2022-03-31' then after_2022_hikes end)
            from month
            """
        ).fetchone()
    finally:
        connection.close()
    assert january_nodur == 1
    assert june == 0
    assert JUNE_2020 == 5
    assert april_recession is True
    assert february_flag is False
    assert march_flag is True


def test_regression_keeps_ten_drivers_and_the_known_oil_coefficient(study_db):
    database, _expected = study_db
    assert statistics_problems(database) == []
    connection = duckdb.connect(str(database), read_only=True)
    try:
        oil_beta, beta_sd, ci_low, ci_high = connection.execute(
            """
            select beta_raw, beta_sd, ci_low, ci_high
            from coefficient
            where industry_code = 'Enrgy'
              and driver_id = 'oil'
              and window_id = 'all_years'
            """
        ).fetchone()
        fits = connection.execute(
            """
            select count(*), min(n_drivers), max(n_drivers), min(r_squared_adj)
            from regression_fit
            """
        ).fetchone()
        windows = connection.execute(
            """
            select count(distinct window_id) from regression_fit
            """
        ).fetchone()[0]
        vif_count = connection.execute(
            "select count(*) from driver_vif where window_id = 'all_years'"
        ).fetchone()[0]
    finally:
        connection.close()
    assert oil_beta == pytest.approx(0.5, abs=1e-6)
    assert ci_low <= beta_sd <= ci_high
    assert fits[:3] == (24, 10, 10)
    assert fits[3] is not None
    assert windows == 2
    assert vif_count == 10


def test_guest_queries_run_on_the_warehouse(study_db):
    database, _expected = study_db
    script = (ROOT / "queries" / "guest.sql").read_text()
    connection = duckdb.connect(str(database), read_only=True)
    try:
        statements = [part.strip() for part in script.split(";") if part.strip()]
        assert len(statements) == 2
        rows = connection.execute(statements[0]).fetchall()
        correlation = connection.execute(statements[1]).fetchone()[0]
    finally:
        connection.close()
    assert rows
    assert rows[0][1] == "Energy"
    assert -1 <= correlation <= 1


def test_snapshot_uses_the_shared_words(study_db):
    database, _expected = study_db
    text = render_snapshot(database)
    lowered = text.lower()
    assert "correlation" in lowered
    assert "excess return" in lowered
    assert "percentage points" in lowered
    assert "energy" in lowered
    assert " ," not in text
    assert "the rest" not in lowered
    assert "since march 2022" not in lowered
    assert "Other" not in text


def test_overview_cards_use_the_full_window(study_db):
    database, _expected = study_db
    connection = duckdb.connect(str(database), read_only=True)
    try:
        rows = connection.execute(
            "select finding_id, label, sentence from finding order by sort_order"
        ).fetchall()
    finally:
        connection.close()
    ids = {row[0] for row in rows}
    assert ids.isdisjoint({"since_2022", "fit"})
    assert "oil" in ids
    for _finding_id, _label, sentence in rows:
        assert sentence.lower().count("percentage points") <= 1
        assert "Other" not in sentence
        assert "since March 2022" not in sentence


def test_sentences_have_no_space_before_punctuation(study_db):
    broken = tidy("The move is 11.8% . Next is October 2026 , 248 (see note ) and 11.8 %.")
    assert SPACE_BEFORE_PUNCTUATION.search(broken) is None
    assert broken == "The move is 11.8%. Next is October 2026, 248 (see note) and 11.8%."

    database, _expected = study_db
    connection = duckdb.connect(str(database), read_only=True)
    try:
        stored = connection.execute(
            """
            select sentence from finding
            union all
            select title from chart_copy
            union all
            select caption from chart_copy
            """
        ).fetchall()
    finally:
        connection.close()
    for (sentence,) in stored:
        assert SPACE_BEFORE_PUNCTUATION.search(sentence) is None, sentence

    for path in (ROOT / "bi" / "pages").glob("*.md"):
        text = path.read_text()
        prose = re.sub(r"```.*?```", "", text, flags=re.S)
        assert SPACE_BEFORE_PUNCTUATION.search(prose) is None, path.name
        assert not re.search(r"/>\s*[.,)%]", text), path.name

    over_time = (ROOT / "bi" / "pages" / "over-time.md").read_text()
    assert "36 months later" in over_time
    assert "largest absolute monthly move" in over_time
    assert "spring 2020" not in over_time.lower()
    assert "May 2020" not in over_time


def test_inflation_stays_on_the_economic_month(study_db):
    database, expected = study_db
    connection = duckdb.connect(str(database), read_only=True)
    try:
        inflation = connection.execute(
            """
            select inflation_move
            from monthly_panel
            where industry_code = 'Enrgy'
              and month_end_date = date '2020-02-29'
            """
        ).fetchone()[0]
        names = [row[0] for row in connection.execute("select industry_name from industry").fetchall()]
        caption = connection.execute(
            """
            select caption
            from chart_copy
            where chart_id = 'release_month'
            """
        ).fetchone()[0]
    finally:
        connection.close()
    assert inflation == pytest.approx(
        percent_change(expected["CPIAUCSL"][1], expected["CPIAUCSL"][0])
    )
    assert names.count("Other") == 1
    assert "economic month" in caption
    assert "release month" in caption
    assert " ," not in caption


def test_release_month_shift_uses_the_prior_print():
    frame = pd.DataFrame(
        {
            "industry_code": ["A", "A", "A"],
            "industry_name": ["Alpha", "Alpha", "Alpha"],
            "month_end_date": pd.to_datetime(["2020-01-31", "2020-02-29", "2020-03-31"]),
            "excess_return": [0.01, 0.02, 0.03],
            "inflation_move": [0.001, 0.004, 0.009],
            "unemployment_move": [0.1, 0.2, -0.1],
        }
    )
    shifted = release_month_panel(frame)
    assert len(shifted) == 2
    assert shifted.iloc[0]["inflation_move"] == pytest.approx(0.001)
    assert shifted.iloc[1]["inflation_move"] == pytest.approx(0.004)
    assert str(shifted.iloc[0]["month_end_date"].date()) == "2020-02-29"


def test_study_export_has_no_raw_series(study_db, tmp_path):
    database, _expected = study_db
    connection = duckdb.connect(str(database))
    try:
        connection.execute(
            """
            create table if not exists open_decision (
                series_role varchar,
                requested_series_id varchar,
                series_id varchar,
                note varchar
            )
            """
        )
    finally:
        connection.close()
    destination = tmp_path / "study.duckdb"
    export_study_database(database, destination)
    connection = duckdb.connect(str(destination), read_only=True)
    try:
        schemas = {
            row[0]
            for row in connection.execute("select schema_name from information_schema.schemata").fetchall()
        }
        tables = {
            row[0]
            for row in connection.execute(
                """
                select table_name from information_schema.tables
                where table_schema = 'main' and table_type = 'BASE TABLE'
                """
            ).fetchall()
        }
        panel_months = connection.execute(
            "select count(distinct month_end_date) from monthly_panel"
        ).fetchone()[0]
    finally:
        connection.close()
    assert "raw" not in schemas
    assert tables == set(STUDY_TABLES)
    assert "fred_observation" not in tables
    assert "french_industry_return" not in tables
    assert panel_months > 0

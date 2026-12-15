"""One command rebuilds the study: extract, then dbt, then the statistics.

Python only downloads. dbt shapes the monthly mart. The statistics step
reads that mart. If the latest month is missing, or more than 3 months
behind, the command stops and does not publish.
"""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import duckdb
import polars as pl
from dotenv import load_dotenv

from analytics.checks import freshness_problem, latest_month, statistics_problems
from analytics.fit import fit_statistics
from analytics.snapshot import write_snapshot
from extract.fred import api_key_from_env, download_fred
from extract.french import download_french
from extract.load import load_raw, write_raw_copies
from extract.paths import repo_root, study_path, warehouse_path
from extract.study_db import export_study_database

ALIGNMENT_START = "<!-- alignment:start -->"
ALIGNMENT_END = "<!-- alignment:end -->"

OPEN_START = "<!-- open:start -->"
OPEN_END = "<!-- open:end -->"


def main() -> None:
    sys.exit(run())


def run() -> int:
    load_dotenv(repo_root() / ".env")
    key = api_key_from_env()
    if not key:
        print(
            "FRED_API_KEY is not set in the environment. "
            "The key is free from the St. Louis Fed. This command never prints it. "
            "Unit tests do not need a key: uv run pytest"
        )
        return 1

    database = warehouse_path()
    try:
        fred, choices = download_fred(key)
        industry, treasury_bill = download_french()
        write_raw_copies(fred, industry, treasury_bill)
        load_raw(database, fred, industry, treasury_bill, choices)
        _run_dbt(database)
        fit_statistics(database)
        _write_open_decisions(database, choices)
        study = study_path()
        export_study_database(database, study)
        _write_open_section(choices)
        _write_alignment_section(study)
    except Exception as exc:
        print(f"Refresh failed: {exc}")
        return 1

    problems = statistics_problems(study)
    if problems:
        print("The statistics checks failed:")
        for problem in problems:
            print(f"- {problem}")
        return 1

    failure = freshness_problem(latest_month(study), date.today())
    if failure:
        print(failure)
        print("The refresh stopped, so the previous build stays in place.")
        return 1

    _print_window(study)
    print(write_snapshot(study))
    print("Checks passed. The warehouse is ready.")
    return 0


def _run_dbt(database) -> None:
    env = os.environ.copy()
    env["US_INDUSTRY_MACRO_DB"] = str(database.resolve())
    env["DBT_SEND_ANONYMOUS_USAGE_STATS"] = "false"
    env["DO_NOT_TRACK"] = "1"
    result = subprocess.run(
        [
            "dbt",
            "build",
            "--project-dir",
            str(repo_root() / "transform"),
            "--profiles-dir",
            str(repo_root() / "transform"),
            "--no-use-colors",
        ],
        cwd=repo_root(),
        env=env,
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stdout)
        sys.stderr.write(result.stderr)
        raise RuntimeError("dbt build failed.")


def _write_open_decisions(database: Path, choices: pl.DataFrame) -> None:
    notes = choices.filter(pl.col("note").is_not_null())
    connection = duckdb.connect(str(database))
    try:
        connection.execute(
            """
            create or replace table open_decision (
                series_role varchar,
                requested_series_id varchar,
                series_id varchar,
                note varchar
            )
            """
        )
        if notes.height:
            connection.register("incoming_notes", notes.to_pandas())
            connection.execute(
                """
                insert into open_decision
                select
                    series_role::varchar,
                    requested_series_id::varchar,
                    series_id::varchar,
                    note::varchar
                from incoming_notes
                """
            )
            connection.unregister("incoming_notes")
        connection.execute("checkpoint")
    finally:
        connection.close()


def _write_open_section(choices: pl.DataFrame) -> None:
    path = repo_root() / "docs" / "decisions.md"
    if not path.exists():
        return
    text = path.read_text()
    if OPEN_START not in text or OPEN_END not in text:
        return
    notes = choices.filter(pl.col("note").is_not_null())["note"].to_list()
    if notes:
        block = "\n".join(f"- {note}" for note in notes)
    else:
        block = "None. This refresh downloaded every series named above."
    before, rest = text.split(OPEN_START, 1)
    _, after = rest.split(OPEN_END, 1)
    path.write_text(f"{before}{OPEN_START}\n{block}\n{OPEN_END}{after}")


def _write_alignment_section(database: Path) -> None:
    path = repo_root() / "docs" / "decisions.md"
    if not path.exists():
        return
    text = path.read_text()
    if ALIGNMENT_START not in text or ALIGNMENT_END not in text:
        return
    connection = duckdb.connect(str(database), read_only=True)
    try:
        row = connection.execute(
            """
            select caption
            from chart_copy
            where chart_id = 'release_month' and window_id = 'all_years'
            """
        ).fetchone()
    finally:
        connection.close()
    if row is None or not row[0]:
        raise RuntimeError("The release-month check was not written.")
    before, rest = text.split(ALIGNMENT_START, 1)
    _, after = rest.split(ALIGNMENT_END, 1)
    path.write_text(f"{before}{ALIGNMENT_START}\n{row[0]}\n{ALIGNMENT_END}{after}")


def _print_window(database) -> None:
    connection = duckdb.connect(str(database), read_only=True)
    try:
        row = connection.execute(
            """
            select min(month_end_date), max(month_end_date), count(distinct month_end_date)
            from monthly_panel
            """
        ).fetchone()
    finally:
        connection.close()
    print(f"Study window: {row[0]} through {row[1]} ({row[2]} months).")

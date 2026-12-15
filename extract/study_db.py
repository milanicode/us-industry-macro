"""Copy the derived study tables into the database that is committed.

The full warehouse keeps the raw FRED and French copies so dbt can rebuild.
That file lives under data/build and is not committed. The study database
keeps the mart and the fitted tables for the study window, and nothing from
the raw schema.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

STUDY_TABLES: tuple[str, ...] = (
    "monthly_panel",
    "pair_correlation",
    "coefficient",
    "regression_fit",
    "rolling_correlation",
    "driver_correlation",
    "driver_vif",
    "finding",
    "chart_copy",
    "recession_span",
    "series",
    "industry",
    "month",
    "open_decision",
)


def export_study_database(warehouse: Path, destination: Path) -> None:
    """Write a new study database with the derived tables and no raw schema.

    monthly_panel is already limited to months in which all ten moves exist,
    which is the study window.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        destination.unlink()
    wal = Path(str(destination) + ".wal")
    if wal.exists():
        wal.unlink()

    connection = duckdb.connect(str(destination))
    try:
        escaped = str(warehouse.resolve()).replace("'", "''")
        connection.execute(f"attach '{escaped}' as source (read_only)")
        missing = [
            table
            for table in STUDY_TABLES
            if connection.execute(
                """
                select count(*)
                from source.information_schema.tables
                where table_schema = 'main' and table_name = ?
                """,
                [table],
            ).fetchone()[0]
            == 0
        ]
        if missing:
            raise RuntimeError(f"The warehouse is missing study tables: {', '.join(missing)}.")
        for table in STUDY_TABLES:
            connection.execute(f"create table {table} as select * from source.main.{table}")
        connection.execute("detach source")
        connection.execute("checkpoint")
    finally:
        connection.close()
    _reject_raw_schema(destination)


def _reject_raw_schema(destination: Path) -> None:
    connection = duckdb.connect(str(destination), read_only=True)
    try:
        schemas = {
            row[0]
            for row in connection.execute(
                "select schema_name from information_schema.schemata"
            ).fetchall()
        }
        tables = {
            row[0]
            for row in connection.execute(
                """
                select table_name
                from information_schema.tables
                where table_schema = 'main' and table_type = 'BASE TABLE'
                """
            ).fetchall()
        }
    finally:
        connection.close()
    if "raw" in schemas:
        raise RuntimeError("The study database still has a raw schema.")
    if tables != set(STUDY_TABLES):
        raise RuntimeError(f"The study database tables are {sorted(tables)}.")

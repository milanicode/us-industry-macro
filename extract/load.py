"""Load the unchanged copies into the warehouse. dbt shapes them after this."""

from __future__ import annotations

import tempfile
from pathlib import Path

import duckdb
import polars as pl

from extract.fred import default_series_choices
from extract.paths import raw_dir


def write_raw_copies(
    fred: pl.DataFrame,
    industry: pl.DataFrame,
    treasury_bill: pl.DataFrame,
) -> None:
    """Save the downloaded copies under data/raw. That folder is not committed."""
    folder = raw_dir()
    folder.mkdir(parents=True, exist_ok=True)
    fred.write_parquet(folder / "fred_observation.parquet")
    industry.write_parquet(folder / "french_industry_return.parquet")
    treasury_bill.write_parquet(folder / "french_treasury_bill.parquet")


def load_raw(
    db_path: Path,
    fred: pl.DataFrame,
    industry: pl.DataFrame,
    treasury_bill: pl.DataFrame,
    series_choice: pl.DataFrame | None = None,
) -> None:
    """Replace the raw tables in the warehouse with these copies."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    choice = default_series_choices() if series_choice is None else series_choice
    connection = duckdb.connect(str(db_path))
    try:
        connection.execute("create schema if not exists raw")
        _replace(connection, "raw.fred_observation", fred)
        _replace(connection, "raw.french_industry_return", industry)
        _replace(connection, "raw.french_treasury_bill", treasury_bill)
        _replace(connection, "raw.series_choice", choice)
        connection.execute("checkpoint")
    finally:
        connection.close()


def _replace(connection: duckdb.DuckDBPyConnection, table: str, frame: pl.DataFrame) -> None:
    # Parquet keeps this working on the DuckDB build the site also reads.
    with tempfile.NamedTemporaryFile(suffix=".parquet") as handle:
        path = Path(handle.name)
        frame.write_parquet(path)
        connection.execute(
            f"create or replace table {table} as select * from read_parquet(?)",
            [str(path)],
        )

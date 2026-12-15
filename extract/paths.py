"""Where the study keeps its files. The warehouse is the one database file."""

from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def warehouse_path() -> Path:
    """Full warehouse, including the raw copies. This file is not committed."""
    return repo_root() / "data" / "build" / "warehouse.duckdb"


def study_path() -> Path:
    """Slim study database. This file is the one that is committed."""
    return repo_root() / "data" / "study.duckdb"


def raw_dir() -> Path:
    return repo_root() / "data" / "raw"

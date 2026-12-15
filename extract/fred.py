"""Turn a FRED response into rows. The download adds nothing and drops nothing.

If a named series is unavailable, the download tries the listed substitute
and records the change. It never prints the API key. If the named series
and every substitute fail, the download stops.
"""

from __future__ import annotations

import os
from datetime import date

import httpx
import polars as pl

from extract.catalog import DOWNLOAD_START, DRIVERS, RECESSION_SERIES_ID, download_series_ids

FRED_URL = "https://api.stlouisfed.org/fred/series/observations"

# Substitutes are used only when the named series returns no data.
# Each use is an open decision. Add a pair only with a written reason.
FALLBACKS: dict[str, tuple[str, ...]] = {}


def observations_from_response(series_id: str, payload: dict) -> list[dict]:
    """One row per observation. A FRED missing value (".") becomes null."""
    if "error_message" in payload:
        raise RuntimeError(f"FRED refused {series_id}: {payload['error_message']}")
    rows: list[dict] = []
    for observation in payload.get("observations", []):
        raw = observation.get("value", ".")
        value = None if raw in (".", "", None) else float(raw)
        rows.append(
            {
                "series_id": series_id,
                "obs_date": date.fromisoformat(observation["date"]),
                "value": value,
            }
        )
    return rows


def observations_frame(rows: list[dict]) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={
            "series_id": pl.Utf8,
            "obs_date": pl.Date,
            "value": pl.Float64,
        },
    )


def series_choice_frame(rows: list[dict]) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={
            "series_role": pl.Utf8,
            "series_id": pl.Utf8,
            "requested_series_id": pl.Utf8,
            "note": pl.Utf8,
        },
    )


def default_series_choices() -> pl.DataFrame:
    """The series named in the catalog, with no substitution."""
    rows = [
        {
            "series_role": driver.driver_id,
            "series_id": driver.series_id,
            "requested_series_id": driver.series_id,
            "note": None,
        }
        for driver in DRIVERS
    ]
    rows.append(
        {
            "series_role": "recession",
            "series_id": RECESSION_SERIES_ID,
            "requested_series_id": RECESSION_SERIES_ID,
            "note": None,
        }
    )
    return series_choice_frame(rows)


def download_fred(
    api_key: str, client: httpx.Client | None = None
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Download the ten drivers and the recession label from 2003-01-01.

    Returns the observations and the series actually used. The key is sent
    to FRED and is never printed.
    """
    owns_client = client is None
    if client is None:
        client = httpx.Client(
            timeout=90.0,
            follow_redirects=True,
            headers={"User-Agent": "us-industry-macro/0.1"},
        )
    frames: list[pl.DataFrame] = []
    choices: list[dict] = []
    try:
        for series_id in download_series_ids():
            actual_id, rows, note = _download_with_fallback(client, series_id, api_key)
            frame = observations_frame(rows)
            if frame.filter(pl.col("value").is_not_null()).is_empty():
                raise RuntimeError(f"FRED returned no values for {actual_id}.")
            if note:
                print(note)
            else:
                print(f"Downloaded {actual_id}: {frame.height} rows.")
            frames.append(frame)
            choices.append(
                {
                    "series_role": _role(series_id),
                    "series_id": actual_id,
                    "requested_series_id": series_id,
                    "note": note,
                }
            )
    finally:
        if owns_client:
            client.close()
    return pl.concat(frames), series_choice_frame(choices)


def _download_with_fallback(
    client: httpx.Client, series_id: str, api_key: str
) -> tuple[str, list[dict], str | None]:
    candidates = (series_id, *FALLBACKS.get(series_id, ()))
    errors: list[str] = []
    for candidate in candidates:
        try:
            rows = _download_one(client, candidate, api_key)
        except RuntimeError as exc:
            errors.append(str(exc))
            continue
        if not any(row["value"] is not None for row in rows):
            errors.append(f"FRED returned no values for {candidate}.")
            continue
        if candidate == series_id:
            return candidate, rows, None
        note = (
            f"{_role(series_id)} uses {candidate} because {series_id} was unavailable "
            f"({errors[0]})."
        )
        return candidate, rows, note
    raise RuntimeError(errors[-1] if errors else f"FRED returned no values for {series_id}.")


def _download_one(client: httpx.Client, series_id: str, api_key: str) -> list[dict]:
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": DOWNLOAD_START,
        "limit": 100000,
    }
    try:
        response = client.get(FRED_URL, params=params)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        status = getattr(getattr(exc, "response", None), "status_code", "error")
        raise RuntimeError(f"FRED download failed for {series_id} (HTTP {status}).") from None
    return observations_from_response(series_id, response.json())


def _role(series_id: str) -> str:
    for driver in DRIVERS:
        if driver.series_id == series_id:
            return driver.driver_id
    if series_id == RECESSION_SERIES_ID:
        return "recession"
    return series_id


def api_key_from_env() -> str:
    return os.environ.get("FRED_API_KEY", "").strip()

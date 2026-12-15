"""Read the Kenneth French monthly files. The zip is not kept.

The industry file's first block is the value-weighted monthly gain.
Larger companies count for more. That is the usual market weighting.
The annual block at the bottom is skipped. Percent units and the
missing markers are kept for dbt to handle.
"""

from __future__ import annotations

import io
import zipfile

import httpx
import polars as pl

# The library's own file names. The zip is downloaded into memory and not stored.
INDUSTRY_ZIP_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/12_Industry_Portfolios_CSV.zip"
)
FACTORS_ZIP_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip"
)


def parse_industry_monthly(text: str) -> list[dict]:
    """Value-weighted monthly industry gains, in percent, including missing markers."""
    lines = text.splitlines()
    start = _find_line(lines, "Average Value Weighted Returns -- Monthly")
    header = _split_csv(lines[start + 1])
    codes = [cell for cell in header[1:] if cell]
    rows: list[dict] = []
    for line in lines[start + 2 :]:
        if not line.strip():
            break
        cells = _split_csv(line)
        label = cells[0]
        if not (label.isdigit() and len(label) == 6):
            break
        month = int(label)
        for code, raw in zip(codes, cells[1:]):
            if raw == "":
                continue
            rows.append(
                {
                    "month_yyyymm": month,
                    "industry_code": code,
                    "total_return_percent": float(raw),
                }
            )
    if not rows:
        raise ValueError("The value-weighted monthly industry block was empty.")
    return rows


def parse_treasury_bill_monthly(text: str) -> list[dict]:
    """The monthly Treasury-bill gain, in percent, from the factors file.

    The annual block is ignored. RF is the gain on a one-month Treasury bill.
    """
    lines = text.splitlines()
    header_at = None
    for index, line in enumerate(lines):
        if "Annual" in line:
            break
        cells = _split_csv(line)
        if "RF" in cells:
            header_at = index
            rf_column = cells.index("RF")
            break
    if header_at is None:
        raise ValueError("The monthly Treasury-bill column was not in the factors file.")
    rows: list[dict] = []
    for line in lines[header_at + 1 :]:
        if "Annual" in line:
            break
        if not line.strip():
            continue
        cells = _split_csv(line)
        label = cells[0]
        if not (label.isdigit() and len(label) == 6):
            break
        raw = cells[rf_column] if rf_column < len(cells) else ""
        if raw == "":
            continue
        rows.append({"month_yyyymm": int(label), "treasury_bill_percent": float(raw)})
    if not rows:
        raise ValueError("The monthly Treasury-bill block was empty.")
    return rows


def industry_frame(rows: list[dict]) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={
            "month_yyyymm": pl.Int64,
            "industry_code": pl.Utf8,
            "total_return_percent": pl.Float64,
        },
    )


def treasury_bill_frame(rows: list[dict]) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={"month_yyyymm": pl.Int64, "treasury_bill_percent": pl.Float64},
    )


def download_french(client: httpx.Client | None = None) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Download both French files into memory and return the monthly blocks."""
    owns_client = client is None
    if client is None:
        client = httpx.Client(
            timeout=90.0,
            follow_redirects=True,
            headers={"User-Agent": "us-industry-macro/0.1"},
        )
    try:
        industry_text = _zip_text(client, INDUSTRY_ZIP_URL, "industry file")
        factors_text = _zip_text(client, FACTORS_ZIP_URL, "factors file")
    finally:
        if owns_client:
            client.close()
    industry = industry_frame(parse_industry_monthly(industry_text))
    bill = treasury_bill_frame(parse_treasury_bill_monthly(factors_text))
    print(f"Downloaded industry gains: {industry.height} rows.")
    print(f"Downloaded Treasury-bill gains: {bill.height} rows.")
    return industry, bill


def _zip_text(client: httpx.Client, url: str, label: str) -> str:
    try:
        response = client.get(url)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        status = getattr(getattr(exc, "response", None), "status_code", "error")
        raise RuntimeError(f"French download failed for the {label} (HTTP {status}).") from None
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        name = next(item for item in archive.namelist() if not item.endswith("/"))
        return archive.read(name).decode("latin-1")


def _find_line(lines: list[str], phrase: str) -> int:
    for index, line in enumerate(lines):
        if phrase in line:
            return index
    raise ValueError(f"Could not find {phrase}.")


def _split_csv(line: str) -> list[str]:
    return [cell.strip() for cell in line.split(",")]

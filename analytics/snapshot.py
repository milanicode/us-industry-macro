"""Rewrite the README findings from the fitted tables.

The site reads the same finding rows. This block is the key-findings
section in the README after a refresh that passed the checks. Numbers
stay inside the snapshot markers so the next refresh can replace them.
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from analytics.narrative import PARTS
from extract.paths import repo_root

START = "<!-- snapshot:start -->"
END = "<!-- snapshot:end -->"

SITE = "https://milanicode.github.io/us-industry-macro"

SEE_IT = {
    "oil": f"The [heatmap]({SITE}/heatmap) and [controlled effects]({SITE}/effects).",
    "fear": f"The [heatmap]({SITE}/heatmap).",
    "rates": f"[Controlled effects]({SITE}/effects).",
    "dollar": f"The [heatmap]({SITE}/heatmap).",
    "credit": f"[Controlled effects]({SITE}/effects).",
    "vif": f"[Drivers versus drivers]({SITE}/drivers).",
}


def render_snapshot(db_path: Path) -> str:
    connection = duckdb.connect(str(db_path), read_only=True)
    try:
        window = connection.execute(
            """
            select
                min(month_end_date) as study_start,
                max(month_end_date) as as_of,
                count(distinct month_end_date) as n_months
            from monthly_panel
            """
        ).fetchone()
        findings = connection.execute(
            "select finding_id, label, sentence from finding order by sort_order"
        ).fetchall()
        tables = {row[0] for row in connection.execute("show tables").fetchall()}
        if "open_decision" in tables:
            notes = [
                row[0]
                for row in connection.execute(
                    "select note from open_decision where note is not null"
                ).fetchall()
            ]
        else:
            notes = []
        stored = connection.execute(
            """
            select title
            from chart_copy
            where chart_id = 'study_window' and window_id = 'all_years'
            """
        ).fetchone()
    finally:
        connection.close()

    if window is None or window[0] is None or not findings:
        raise RuntimeError("The fitted tables do not have findings yet.")

    if stored and stored[0]:
        lead = stored[0]
    else:
        lead = (
            f"The study covers {_month_label(window[0])} through {_month_label(window[1])}, "
            f"{window[2]} complete months."
        )
    blocks = [lead, ""]
    for finding_id, label, sentence in findings:
        data, business = _parts(sentence)
        blocks.append(f"### {label}")
        blocks.append("")
        blocks.append(f"**What the data shows.** {data}")
        blocks.append("")
        if business:
            blocks.append(f"**What it means for a business.** {business}")
            blocks.append("")
        see = SEE_IT.get(str(finding_id))
        if see:
            blocks.append(f"**See it.** {see}")
            blocks.append("")
    if notes:
        blocks.append(" ".join(notes))
        blocks.append("")
    return "\n".join(blocks).rstrip() + "\n"


def write_snapshot(db_path: Path) -> str:
    block = render_snapshot(db_path)
    readme = repo_root() / "README.md"
    text = readme.read_text()
    if START not in text or END not in text:
        raise RuntimeError("README is missing the snapshot markers.")
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    readme.write_text(f"{before}{START}\n{block}{END}{after}")
    return block


def _parts(sentence: str) -> tuple[str, str]:
    if PARTS in sentence:
        data, business = sentence.split(PARTS, 1)
        return data.strip(), business.strip()
    return sentence.strip(), ""


def _month_label(value) -> str:
    if hasattr(value, "strftime"):
        return value.strftime("%B %Y")
    return str(value)

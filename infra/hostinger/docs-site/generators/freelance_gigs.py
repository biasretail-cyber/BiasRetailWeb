"""Freelance Gigs → ops/freelance-gigs.json.

Parses the "Freelance Gigs" Outline doc's primary Markdown table and emits a
structured JSON list. Freelance gigs differ from retained Clients in two ways:
  1. They're short-lived and usually done by one partner solo.
  2. Their "client" is often ad-hoc and not in the Clients Roster, so `client`
     here is a free-text string, not a slug reference.

Money (received/invoiced amounts) is tracked in Akaunting with a `freelance`
tag — NOT here. This file is about *what the partner is doing*, not bookkeeping.

Expected Outline shape:

    | Slug           | Name              | Partner | Client              | Status | Start      | End        | Notes |
    |----------------|-------------------|---------|---------------------|--------|------------|------------|-------|
    | landing-rebuild| Landing rebuild   | jasim   | Acme via Upwork     | active | 2026-04-02 | 2026-04-12 | …     |
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from . import GeneratorError
from ._common import extract_tables, table_to_records

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


SLUG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ALLOWED_STATUSES = {"lead", "active", "delivered", "paid", "cancelled"}


def _validate_row(idx: int, row: dict[str, str]) -> dict[str, str]:
    slug = row.get("slug", "").strip().lower()
    if not slug:
        raise GeneratorError(
            f"Freelance Gigs row {idx}: `slug` is empty. Every gig needs a lowercase-hyphenated slug."
        )
    if not SLUG_PATTERN.match(slug):
        raise GeneratorError(
            f"Freelance Gigs row {idx}: slug {slug!r} must be lowercase ASCII, digits, or hyphens (no spaces)."
        )

    name = row.get("name", "").strip()
    if not name:
        raise GeneratorError(f"Freelance Gigs row {idx} ({slug}): `name` is empty.")

    partner = row.get("partner", "").strip()
    if not partner:
        raise GeneratorError(
            f"Freelance Gigs row {idx} ({slug}): `partner` is empty. Name the partner running the gig."
        )

    status = (row.get("status") or "active").strip().lower() or "active"
    if status not in ALLOWED_STATUSES:
        raise GeneratorError(
            f"Freelance Gigs row {idx} ({slug}): status {status!r} not in {sorted(ALLOWED_STATUSES)}."
        )

    return {
        "slug": slug,
        "name": name,
        "partner": partner,
        "client": row.get("client", "").strip(),
        "status": status,
        "start": row.get("start", "").strip(),
        "end": row.get("end", "").strip(),
        "notes": row.get("notes", "").strip(),
    }


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    tables = extract_tables(markdown_text)
    if not tables:
        raise GeneratorError(
            "Freelance Gigs: no Markdown table found. Add a table with columns "
            "Slug / Name / Partner / Client / Status / Start / End / Notes."
        )

    chosen: list[list[str]] | None = None
    for table in tables:
        if table and any("slug" in cell.lower() for cell in table[0]):
            chosen = table
            break
    if chosen is None:
        chosen = tables[0]

    rows = table_to_records(chosen)
    if not rows:
        raise GeneratorError("Freelance Gigs: the table has a header row but no gig rows.")

    gigs = [_validate_row(i + 1, row) for i, row in enumerate(rows)]

    seen: set[str] = set()
    for gig in gigs:
        if gig["slug"] in seen:
            raise GeneratorError(
                f"Freelance Gigs: duplicate slug {gig['slug']!r}. Each gig needs a unique slug."
            )
        seen.add(gig["slug"])

    payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "gigs": gigs,
    }

    json_path = ctx.repo_root / "ops" / "freelance-gigs.json"
    return [(json_path, payload)]

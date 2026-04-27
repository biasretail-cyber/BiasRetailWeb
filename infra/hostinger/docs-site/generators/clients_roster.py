"""Clients Roster → ops/clients.json.

Parses the "Clients Roster" Outline doc's primary Markdown table and emits a
structured JSON list. Every row must have a non-empty `slug`. `status` defaults
to `active` if omitted.

Expected Outline shape:

    | Slug     | Name      | Status   | Primary contact      | Contract start | Notes |
    |----------|-----------|----------|----------------------|----------------|-------|
    | acme     | Acme Corp | active   | Jane Doe <j@acme.io> | 2026-03-01     | …     |
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from . import GeneratorError
from ._common import extract_tables, slugify, table_to_records

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


SLUG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ALLOWED_STATUSES = {"active", "paused", "archived", "prospect"}


def _validate_row(idx: int, row: dict[str, str]) -> dict[str, str]:
    slug = row.get("slug", "").strip().lower()
    if not slug:
        raise GeneratorError(
            f"Clients Roster row {idx}: `slug` is empty. Every client needs a lowercase-hyphenated slug."
        )
    if not SLUG_PATTERN.match(slug):
        raise GeneratorError(
            f"Clients Roster row {idx}: slug {slug!r} must be lowercase ASCII, digits, or hyphens (no spaces)."
        )

    status = (row.get("status") or "active").strip().lower() or "active"
    if status not in ALLOWED_STATUSES:
        raise GeneratorError(
            f"Clients Roster row {idx}: status {status!r} not in {sorted(ALLOWED_STATUSES)}."
        )

    name = row.get("name", "").strip()
    if not name:
        raise GeneratorError(f"Clients Roster row {idx} ({slug}): `name` is empty.")

    return {
        "slug": slug,
        "name": name,
        "status": status,
        "primary_contact": row.get("primary_contact", "").strip(),
        "contract_start": row.get("contract_start", "").strip(),
        "notes": row.get("notes", "").strip(),
    }


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    tables = extract_tables(markdown_text)
    if not tables:
        raise GeneratorError(
            "Clients Roster: no Markdown table found. Add a table with columns "
            "Slug / Name / Status / Primary contact / Contract start / Notes."
        )

    # Pick the first table that has a 'slug' header.
    chosen: list[list[str]] | None = None
    for table in tables:
        if table and any("slug" in cell.lower() for cell in table[0]):
            chosen = table
            break
    if chosen is None:
        chosen = tables[0]

    rows = table_to_records(chosen)
    if not rows:
        raise GeneratorError("Clients Roster: the table has a header row but no client rows.")

    clients = [_validate_row(i + 1, row) for i, row in enumerate(rows)]

    # Detect duplicate slugs
    seen: set[str] = set()
    for client in clients:
        if client["slug"] in seen:
            raise GeneratorError(
                f"Clients Roster: duplicate slug {client['slug']!r}. "
                "Each client needs a unique slug."
            )
        seen.add(client["slug"])

    payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "clients": clients,
    }

    json_path = ctx.repo_root / "ops" / "clients.json"
    return [(json_path, payload)]


# Re-export slugify so other code can produce matching slugs if needed.
__all__ = ["generate", "slugify"]

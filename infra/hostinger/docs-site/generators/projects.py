"""Projects → ops/projects.json.

Parses the "Projects" Outline doc's primary Markdown table and emits a structured
JSON list of active engagements. Each project carries a `client_slug` reference
to a slug in the Clients Roster; the reference is validated as a *slug format*
here, but cross-file existence is checked downstream (portal) rather than at
sync time — keeps generators decoupled.

Expected Outline shape:

    | Slug    | Name         | Client    | Status      | Owner | Start      | End        | Notes |
    |---------|--------------|-----------|-------------|-------|------------|------------|-------|
    | acme-rev| Acme revamp  | acme-corp | in-progress | jasim | 2026-03-15 | 2026-06-30 | …     |

Status defaults to `in-progress`. Dates are free-form strings (ISO recommended)
and are not parsed — the portal can format them as it likes.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from . import GeneratorError
from ._common import extract_tables, table_to_records

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


SLUG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ALLOWED_STATUSES = {"planned", "in-progress", "blocked", "done", "archived"}


def _validate_row(idx: int, row: dict[str, str]) -> dict[str, str]:
    slug = row.get("slug", "").strip().lower()
    if not slug:
        raise GeneratorError(
            f"Projects row {idx}: `slug` is empty. Every project needs a lowercase-hyphenated slug."
        )
    if not SLUG_PATTERN.match(slug):
        raise GeneratorError(
            f"Projects row {idx}: slug {slug!r} must be lowercase ASCII, digits, or hyphens (no spaces)."
        )

    name = row.get("name", "").strip()
    if not name:
        raise GeneratorError(f"Projects row {idx} ({slug}): `name` is empty.")

    client_slug = row.get("client", "").strip().lower()
    if client_slug and not SLUG_PATTERN.match(client_slug):
        raise GeneratorError(
            f"Projects row {idx} ({slug}): client {client_slug!r} must be a lowercase-hyphenated slug "
            "that matches an entry in the Clients Roster (or blank for internal work)."
        )

    status = (row.get("status") or "in-progress").strip().lower() or "in-progress"
    if status not in ALLOWED_STATUSES:
        raise GeneratorError(
            f"Projects row {idx} ({slug}): status {status!r} not in {sorted(ALLOWED_STATUSES)}."
        )

    return {
        "slug": slug,
        "name": name,
        "client_slug": client_slug,
        "status": status,
        "owner": row.get("owner", "").strip(),
        "start": row.get("start", "").strip(),
        "end": row.get("end", "").strip(),
        "notes": row.get("notes", "").strip(),
    }


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    tables = extract_tables(markdown_text)
    if not tables:
        raise GeneratorError(
            "Projects: no Markdown table found. Add a table with columns "
            "Slug / Name / Client / Status / Owner / Start / End / Notes."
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
        raise GeneratorError("Projects: the table has a header row but no project rows.")

    projects = [_validate_row(i + 1, row) for i, row in enumerate(rows)]

    seen: set[str] = set()
    for project in projects:
        if project["slug"] in seen:
            raise GeneratorError(
                f"Projects: duplicate slug {project['slug']!r}. Each project needs a unique slug."
            )
        seen.add(project["slug"])

    payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "projects": projects,
    }

    json_path = ctx.repo_root / "ops" / "projects.json"
    return [(json_path, payload)]

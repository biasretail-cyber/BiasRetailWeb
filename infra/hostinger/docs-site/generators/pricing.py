"""Pricing → marketing/pricing.json.

Parses the "Pricing" Outline doc's rate-card table and emits structured JSON
for the invoice template and the marketing site.

Expected Outline shape:

    | Code       | Name                    | Unit  | Rate   | Currency |
    |------------|-------------------------|-------|--------|----------|
    | eng-hourly | Engineering (hourly)    | hour  | 150    | USD      |
    | retainer-s | Retainer (small, /mo)   | month | 4000   | USD      |

Rates must be numeric (int or decimal). Currency defaults to USD.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from . import GeneratorError
from ._common import extract_tables, table_to_records

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


CODE_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
CURRENCY_PATTERN = re.compile(r"^[A-Z]{3}$")
ALLOWED_UNITS = {"hour", "day", "week", "month", "year", "project", "unit", "fixed"}


def _parse_rate(raw: str, line: int, code: str) -> float:
    cleaned = raw.replace(",", "").replace("$", "").strip()
    if not cleaned:
        raise GeneratorError(f"Pricing row {line} ({code}): rate is empty.")
    try:
        value = float(cleaned)
    except ValueError:
        raise GeneratorError(
            f"Pricing row {line} ({code}): rate {raw!r} is not numeric."
        ) from None
    if value < 0:
        raise GeneratorError(f"Pricing row {line} ({code}): rate must be non-negative.")
    return value


def _validate_row(idx: int, row: dict[str, str]) -> dict[str, object]:
    code = row.get("code", "").strip().lower()
    if not code:
        raise GeneratorError(
            f"Pricing row {idx}: `code` is empty. Every item needs a short machine code."
        )
    if not CODE_PATTERN.match(code):
        raise GeneratorError(
            f"Pricing row {idx}: code {code!r} must be lowercase alphanumeric with optional hyphens/underscores."
        )

    name = row.get("name", "").strip()
    if not name:
        raise GeneratorError(f"Pricing row {idx} ({code}): `name` is empty.")

    unit = (row.get("unit") or "").strip().lower() or "unit"
    if unit not in ALLOWED_UNITS:
        raise GeneratorError(
            f"Pricing row {idx} ({code}): unit {unit!r} not in {sorted(ALLOWED_UNITS)}."
        )

    rate = _parse_rate(row.get("rate", ""), idx, code)

    currency = (row.get("currency") or "USD").strip().upper() or "USD"
    if not CURRENCY_PATTERN.match(currency):
        raise GeneratorError(
            f"Pricing row {idx} ({code}): currency {currency!r} must be a 3-letter ISO code."
        )

    return {
        "code": code,
        "name": name,
        "unit": unit,
        "rate": rate,
        "currency": currency,
    }


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    tables = extract_tables(markdown_text)
    if not tables:
        raise GeneratorError(
            "Pricing: no Markdown table found. Add a table with columns "
            "Code / Name / Unit / Rate / Currency."
        )

    chosen: list[list[str]] | None = None
    for table in tables:
        if table and any("code" in cell.lower() for cell in table[0]):
            chosen = table
            break
    if chosen is None:
        chosen = tables[0]

    rows = table_to_records(chosen)
    if not rows:
        raise GeneratorError("Pricing: the table has a header row but no line items.")

    items = [_validate_row(i + 1, row) for i, row in enumerate(rows)]

    seen: set[str] = set()
    for item in items:
        code = str(item["code"])
        if code in seen:
            raise GeneratorError(f"Pricing: duplicate code {code!r}.")
        seen.add(code)

    payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "items": items,
    }

    json_path = ctx.repo_root / "marketing" / "pricing.json"
    return [(json_path, payload)]

"""Shared Markdown parsing helpers for content generators.

Kept deliberately small. Each generator imports what it needs.
"""

from __future__ import annotations

import re
import unicodedata


GENERIC_FONT_FAMILIES = {
    "cursive",
    "fantasy",
    "monospace",
    "sans-serif",
    "serif",
    "system-ui",
}


def slugify(value: str) -> str:
    ascii_value = (
        unicodedata.normalize("NFKD", value)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
    )
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")
    return slug or "untitled"


def normalize_label(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def clean_markdown_value(value: str) -> str:
    """Strip surrounding emphasis markers (`, *, _) from a Markdown cell value."""
    cleaned = value.strip()
    while len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {"`", "*", "_"}:
        cleaned = cleaned[1:-1].strip()
    return cleaned


def is_valid_color_value(value: str) -> bool:
    return bool(
        re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value)
        or re.fullmatch(r"(?:rgb|hsl)a?\([^()]+\)", value, flags=re.IGNORECASE)
    )


def extract_bullet_pairs(markdown_text: str) -> list[tuple[str, str]]:
    """Parse `- Label: value` or `* Label: value` lines into pairs."""
    pairs: list[tuple[str, str]] = []
    for line in markdown_text.splitlines():
        match = re.match(r"^\s*[-*]\s+([^:]+):\s*(.+?)\s*$", line)
        if match:
            pairs.append((match.group(1), match.group(2)))
    return pairs


def extract_key_value_pairs(markdown_text: str) -> list[tuple[str, str]]:
    """Parse both `- label: value` bullets AND 2-column Markdown tables into pairs."""
    pairs: list[tuple[str, str]] = []

    for line in markdown_text.splitlines():
        bullet_match = re.match(r"^\s*[-*]\s+([^:]+):\s*(.+?)\s*$", line)
        if bullet_match:
            pairs.append((bullet_match.group(1), bullet_match.group(2)))
            continue

        table_match = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", line)
        if not table_match:
            continue

        label = table_match.group(1).strip()
        if not label or set(label) <= {"-", ":", " "}:
            continue

        pairs.append((label, table_match.group(2)))

    return pairs


def extract_tables(markdown_text: str) -> list[list[list[str]]]:
    """Return every Markdown table as a list of rows (each row is list of cells).

    Header separator rows (| --- | --- |) are consumed and produce no row.
    Non-table lines split tables.
    """
    tables: list[list[list[str]]] = []
    current: list[list[str]] = []

    for line in markdown_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if current:
                tables.append(current)
                current = []
            continue

        # Strip leading + trailing pipes, then split
        inner = stripped.strip("|")
        cells = [cell.strip() for cell in inner.split("|")]

        # Skip the --- separator row
        if all(set(cell) <= {"-", ":", " "} and cell.replace(":", "").strip("-") == "" for cell in cells):
            continue

        current.append(cells)

    if current:
        tables.append(current)

    return tables


def table_to_records(table: list[list[str]]) -> list[dict[str, str]]:
    """Convert a Markdown table (with header row) into a list of {header: cell} dicts."""
    if len(table) < 2:
        return []

    headers = [normalize_label(cell).replace(" ", "_") for cell in table[0]]
    records = []
    for row in table[1:]:
        # Pad/trim the row to match header count
        cells = (row + [""] * len(headers))[: len(headers)]
        record = {header: clean_markdown_value(cell) for header, cell in zip(headers, cells)}
        # Drop entirely-blank rows
        if any(value for value in record.values()):
            records.append(record)
    return records


def extract_h2_sections(markdown_text: str) -> list[tuple[str, str]]:
    """Return (question, answer) pairs from an H2-structured doc.

    Each `## Question` starts a new section; the section body is everything until the
    next H2 or end of doc. Leading/trailing whitespace is trimmed from the body.
    """
    sections: list[tuple[str, str]] = []
    current_heading: str | None = None
    current_body: list[str] = []

    for line in markdown_text.splitlines():
        heading_match = re.match(r"^##\s+(.+?)\s*$", line)
        if heading_match:
            if current_heading is not None:
                sections.append((current_heading, "\n".join(current_body).strip()))
            current_heading = heading_match.group(1).strip()
            current_body = []
        elif current_heading is not None:
            current_body.append(line)

    if current_heading is not None:
        sections.append((current_heading, "\n".join(current_body).strip()))

    return sections

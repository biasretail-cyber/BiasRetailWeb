"""Brand Basics → theme-tokens.json + admin-portal brand-theme.css.

Parses colour + font tokens from the "Brand Basics" Outline doc and emits:
  - marketing/brand/theme-tokens.json  (source of truth JSON)
  - code/web/admin-portal/brand-theme.css  (CSS variables for the portal)

Accepts either bullet syntax (`- Primary color: #56d6ff`) or a 2-column Markdown
table with Name/Value columns. Unknown labels are ignored.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from ._common import (
    GENERIC_FONT_FAMILIES,
    clean_markdown_value,
    extract_key_value_pairs,
    is_valid_color_value,
    normalize_label,
)

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


DEFAULT_TOKENS: dict[str, str] = {
    "accent_color": "#ff8c7a",
    "background_accent_color": "#0e2237",
    "background_color": "#07111f",
    "body_font": "Space Grotesk",
    "border_color": "rgba(149, 194, 255, 0.18)",
    "heading_font": "Space Grotesk",
    "mono_font": "IBM Plex Mono",
    "muted_text_color": "#98aac2",
    "primary_color": "#56d6ff",
    "secondary_color": "#84f5cc",
    "surface_color": "rgba(10, 27, 44, 0.82)",
    "surface_strong_color": "rgba(7, 18, 31, 0.92)",
    "text_color": "#edf4ff",
    "warm_accent_color": "#ffc56e",
}

LABEL_MAP: dict[str, str] = {
    "accent color": "accent_color",
    "background accent color": "background_accent_color",
    "background color": "background_color",
    "body font": "body_font",
    "border color": "border_color",
    "heading font": "heading_font",
    "mono font": "mono_font",
    "muted text color": "muted_text_color",
    "primary color": "primary_color",
    "secondary color": "secondary_color",
    "surface color": "surface_color",
    "surface strong color": "surface_strong_color",
    "text color": "text_color",
    "warm accent color": "warm_accent_color",
}

COLOR_TOKENS: set[str] = {
    "accent_color",
    "background_accent_color",
    "background_color",
    "border_color",
    "muted_text_color",
    "primary_color",
    "secondary_color",
    "surface_color",
    "surface_strong_color",
    "text_color",
    "warm_accent_color",
}


def _parse_tokens(markdown_text: str) -> dict[str, str]:
    tokens = dict(DEFAULT_TOKENS)
    for raw_label, raw_value in extract_key_value_pairs(markdown_text):
        token_name = LABEL_MAP.get(normalize_label(raw_label))
        if not token_name:
            continue

        value = clean_markdown_value(raw_value)
        if not value:
            continue

        if token_name in COLOR_TOKENS:
            if is_valid_color_value(value):
                tokens[token_name] = value
            continue

        tokens[token_name] = value.strip().strip('"').strip("'")

    return tokens


def _css_font_stack(font_name: str, fallback_family: str) -> str:
    cleaned = font_name.strip()
    if not cleaned:
        return fallback_family
    if "," in cleaned:
        return cleaned
    if cleaned.lower() in GENERIC_FONT_FAMILIES:
        return cleaned

    escaped = cleaned.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}", {fallback_family}'


def _google_font_query(font_name: str) -> str | None:
    cleaned = font_name.strip()
    if not cleaned or "," in cleaned or cleaned.lower() in GENERIC_FONT_FAMILIES:
        return None
    if not re.fullmatch(r"[A-Za-z0-9 ]+", cleaned):
        return None
    return f"family={cleaned.replace(' ', '+')}:wght@400;500;700"


def _build_css(tokens: dict[str, str], source: str, synced_at: str) -> str:
    font_queries: list[str] = []
    for token_name in ("heading_font", "body_font", "mono_font"):
        query = _google_font_query(tokens[token_name])
        if query and query not in font_queries:
            font_queries.append(query)

    lines = [
        "/* Generated from Outline Brand Basics. Do not edit by hand. */",
        f"/* Source: {source} */",
        f"/* Synced at: {synced_at} */",
    ]

    if font_queries:
        lines.extend(
            [
                "",
                f'@import url("https://fonts.googleapis.com/css2?{"&".join(font_queries)}&display=swap");',
            ]
        )

    lines.extend(
        [
            "",
            ":root {",
            f"  --brand-heading-font: {_css_font_stack(tokens['heading_font'], 'sans-serif')};",
            f"  --brand-body-font: {_css_font_stack(tokens['body_font'], 'sans-serif')};",
            f"  --brand-mono-font: {_css_font_stack(tokens['mono_font'], 'monospace')};",
            f"  --bg: {tokens['background_color']};",
            f"  --bg-accent: {tokens['background_accent_color']};",
            f"  --panel: {tokens['surface_color']};",
            f"  --panel-strong: {tokens['surface_strong_color']};",
            f"  --line: {tokens['border_color']};",
            f"  --text: {tokens['text_color']};",
            f"  --muted: {tokens['muted_text_color']};",
            f"  --cyan: {tokens['primary_color']};",
            f"  --mint: {tokens['secondary_color']};",
            f"  --amber: {tokens['warm_accent_color']};",
            f"  --coral: {tokens['accent_color']};",
            "}",
        ]
    )

    return "\n".join(lines)


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    tokens = _parse_tokens(markdown_text)

    json_path = ctx.repo_root / "marketing" / "brand" / "theme-tokens.json"
    css_path = ctx.repo_root / "code" / "web" / "admin-portal" / "brand-theme.css"

    json_payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "tokens": tokens,
    }

    return [
        (json_path, json_payload),
        (css_path, _build_css(tokens, ctx.doc_source_path, ctx.synced_at)),
    ]

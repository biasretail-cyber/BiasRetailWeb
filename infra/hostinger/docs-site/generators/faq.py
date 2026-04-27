"""FAQ → marketing/faq.json + ops/sops/faq-index.md.

Parses the "FAQ" Outline doc where each `## Question` heading starts a new entry
and its prose body is the answer. Emits:
  - marketing/faq.json  (structured list for a future FAQ page)
  - ops/sops/faq-index.md  (human-readable index for internal reference)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from . import GeneratorError
from ._common import extract_h2_sections, slugify

if TYPE_CHECKING:
    from . import Artifact, GeneratorContext


def _build_index_markdown(entries: list[dict[str, str]], ctx: "GeneratorContext") -> str:
    lines = [
        "# FAQ (index)",
        "",
        "_Generated from Outline — do not edit by hand._",
        f"_Source: {ctx.doc_source_path}_",
        f"_Synced: {ctx.synced_at}_",
        "",
        "## Questions",
        "",
    ]
    for entry in entries:
        lines.append(f"- [{entry['question']}](#{entry['slug']})")
    lines.append("")

    for entry in entries:
        lines.extend(
            [
                f"## {entry['question']}",
                "",
                entry["answer"] or "_No answer yet._",
                "",
            ]
        )

    return "\n".join(lines).rstrip() + "\n"


def generate(markdown_text: str, ctx: "GeneratorContext") -> list["Artifact"]:
    sections = extract_h2_sections(markdown_text)
    if not sections:
        raise GeneratorError(
            "FAQ: no `## Question` headings found. Structure the doc with one H2 per question."
        )

    entries: list[dict[str, str]] = []
    seen_slugs: set[str] = set()

    for idx, (question, answer) in enumerate(sections, start=1):
        if not question.strip():
            raise GeneratorError(f"FAQ entry {idx}: question heading is empty.")

        slug = slugify(question)
        # Disambiguate collisions deterministically.
        base = slug
        counter = 2
        while slug in seen_slugs:
            slug = f"{base}-{counter}"
            counter += 1
        seen_slugs.add(slug)

        entries.append(
            {
                "slug": slug,
                "question": question.strip(),
                "answer": answer.strip(),
            }
        )

    json_payload = {
        "sourceDocument": ctx.doc_source_path,
        "syncedAt": ctx.synced_at,
        "entries": entries,
    }

    json_path = ctx.repo_root / "marketing" / "faq.json"
    md_path = ctx.repo_root / "ops" / "sops" / "faq-index.md"

    return [
        (json_path, json_payload),
        (md_path, _build_index_markdown(entries, ctx)),
    ]

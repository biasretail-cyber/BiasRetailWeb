"""Generator registry for structured Outline docs.

Each generator owns:
  - a set of titles it responds to (case-insensitive, normalized)
  - a `generate(markdown, context)` function that returns a list of Artifacts

The sync script walks the mirror manifest, looks up a generator by doc title, and
calls it. If no generator matches, the doc is just mirrored as prose.

Convention
----------
Structured docs live in an Outline collection called `Data`. The sync itself does
not enforce this — it matches on title so a partner can move docs around freely —
but the convention keeps Outline navigable for humans.

Add a generator
---------------
1. Drop `generators/<name>.py` with a module-level `TITLES` (set[str]) and a
   `generate(markdown, ctx)` function returning `list[Artifact]`.
2. Import and append to ALL_GENERATORS below.
3. That's it. The sync auto-discovers it next run.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Union


# ── Public types ────────────────────────────────────────────────────────
#
# These are defined BEFORE the submodule imports below, because each submodule
# does `from . import GeneratorError` (and some import `Artifact` / `GeneratorContext`).
# Submodules see only the names defined on the package at the time they're imported,
# so the order here matters.

TextArtifact = tuple[Path, str]
JsonArtifact = tuple[Path, dict]
Artifact = Union[TextArtifact, JsonArtifact]


class GeneratorError(Exception):
    """Raised when a generator's input fails validation.

    The sync script catches these and aborts the run without writing artifacts,
    so bad partner input never half-ships.
    """


@dataclass
class GeneratorContext:
    repo_root: Path
    mirror_dir: Path
    synced_at: str
    doc_title: str
    doc_source_path: str  # repo-relative, e.g. "infra/hostinger/docs-site/mirror/data/pricing/README.md"


@dataclass
class GeneratorResult:
    name: str
    written_paths: list[Path] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Generator:
    name: str
    titles: set[str]
    generate: Callable[[str, "GeneratorContext"], list["Artifact"]]


# ── Submodule imports ───────────────────────────────────────────────────
# Pulled in AFTER the types above, so `from . import GeneratorError` resolves.

from . import brand_basics, clients_roster, faq, freelance_gigs, pricing, projects  # noqa: E402


# ── Registry ────────────────────────────────────────────────────────────

ALL_GENERATORS: list[Generator] = [
    Generator(
        name="Brand Basics",
        titles={"brand basics", "brand", "brand-basics"},
        generate=brand_basics.generate,
    ),
    Generator(
        name="Clients Roster",
        titles={"clients roster", "clients", "client roster"},
        generate=clients_roster.generate,
    ),
    Generator(
        name="Pricing",
        titles={"pricing", "rate card", "price list"},
        generate=pricing.generate,
    ),
    Generator(
        name="FAQ",
        titles={"faq", "frequently asked questions"},
        generate=faq.generate,
    ),
    Generator(
        name="Projects",
        titles={"projects", "active projects", "engagements"},
        generate=projects.generate,
    ),
    Generator(
        name="Freelance Gigs",
        titles={"freelance gigs", "freelance", "gigs", "side gigs"},
        generate=freelance_gigs.generate,
    ),
]


def find_generator(doc_title: str) -> Generator | None:
    key = doc_title.strip().lower()
    for gen in ALL_GENERATORS:
        if key in gen.titles:
            return gen
    return None


# ── Dispatcher ──────────────────────────────────────────────────────────

def _write_artifact(artifact: Artifact) -> Path:
    path, payload = artifact
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(payload, dict):
        path.write_text(f"{json.dumps(payload, indent=2, sort_keys=True)}\n", encoding="utf-8")
    else:
        text = payload if payload.endswith("\n") else payload + "\n"
        path.write_text(text, encoding="utf-8")
    return path


def run_generators(
    repo_root: Path,
    mirror_dir: Path,
    manifest_documents: list[dict[str, Any]],
    synced_at: str,
) -> list[GeneratorResult]:
    """Dispatch every mirrored doc through its matching generator, if any.

    Called after the mirror has been atomically swapped into place. Reads each
    doc's Markdown from disk (not from the live API) so generator output matches
    the committed mirror.
    """
    results: list[GeneratorResult] = []
    seen_titles: dict[str, str] = {}

    for doc in manifest_documents:
        title = doc.get("title") or ""
        gen = find_generator(title)
        if gen is None:
            continue

        # Warn if the same title matches twice — ambiguous ownership.
        prior_path = seen_titles.get(title.lower())
        if prior_path:
            result = GeneratorResult(
                name=gen.name,
                warnings=[
                    f"Duplicate doc titled {title!r}: {prior_path} and {doc['path']}. "
                    "Generator skipped the second occurrence.",
                ],
            )
            results.append(result)
            continue
        seen_titles[title.lower()] = doc["path"]

        doc_path = repo_root / doc["path"]
        if not doc_path.exists():
            results.append(
                GeneratorResult(
                    name=gen.name,
                    warnings=[f"Mirror file missing for {title!r}: {doc_path}"],
                )
            )
            continue

        markdown = doc_path.read_text(encoding="utf-8")
        ctx = GeneratorContext(
            repo_root=repo_root,
            mirror_dir=mirror_dir,
            synced_at=synced_at,
            doc_title=title,
            doc_source_path=str(doc_path.relative_to(repo_root)).replace(os.sep, "/"),
        )

        artifacts = gen.generate(markdown, ctx)

        written = [_write_artifact(artifact) for artifact in artifacts]
        results.append(GeneratorResult(name=gen.name, written_paths=written))

    return results


__all__ = [
    "ALL_GENERATORS",
    "Artifact",
    "Generator",
    "GeneratorContext",
    "GeneratorError",
    "GeneratorResult",
    "find_generator",
    "run_generators",
]

#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import error, request


SCRIPT_PATH = Path(__file__).resolve()
DEFAULT_REPO_ROOT = SCRIPT_PATH.parents[3]
DEFAULT_OUT_DIR = Path("infra/hostinger/docs-site/mirror")
DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_LIMIT = 100
BRAND_DOC_RELATIVE_PATH = Path("marketing/brand-basics/README.md")
BRAND_THEME_JSON_RELATIVE_PATH = Path("marketing/brand/theme-tokens.json")
ADMIN_THEME_CSS_RELATIVE_PATH = Path("code/web/admin-portal/brand-theme.css")

DEFAULT_THEME_TOKENS = {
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

THEME_LABEL_MAP = {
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

COLOR_TOKEN_NAMES = {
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


def ensure_trailing_newline(text: str) -> str:
    return text if text.endswith("\n") else f"{text}\n"


def parse_collection_filters(raw_value: str | None) -> set[str]:
    if not raw_value:
        return set()

    values = {item.strip() for item in raw_value.split(",") if item.strip()}
    return values


def unique_slug(title: str, document_id: str, used_slugs: Counter[str]) -> str:
    base_slug = slugify(title)
    used_slugs[base_slug] += 1

    if used_slugs[base_slug] == 1:
        return base_slug

    return f"{base_slug}-{document_id.split('-')[0]}"


@dataclass
class OutlineClient:
    base_url: str
    token: str
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS

    def post(self, endpoint: str, payload: dict[str, Any] | None = None) -> Any:
        body = dict(payload or {})
        body.setdefault("token", self.token)
        url = f"{self.base_url.rstrip('/')}/api/{endpoint.lstrip('/')}"
        encoded_body = json.dumps(body).encode("utf-8")
        req = request.Request(
            url,
            data=encoded_body,
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
                "User-Agent": "zaadcore-outline-mirror/1.0",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                charset = response.headers.get_content_charset("utf-8")
                return json.loads(response.read().decode(charset))
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").strip()
            raise RuntimeError(
                f"Outline API request failed for {endpoint} with HTTP {exc.code}: {detail}"
            ) from exc
        except error.URLError as exc:
            raise RuntimeError(f"Could not reach Outline API at {url}: {exc.reason}") from exc

    def list_collections(self) -> list[dict[str, Any]]:
        offset = 0
        collections: list[dict[str, Any]] = []

        while True:
            response = self.post(
                "collections.list",
                {
                    "limit": DEFAULT_LIMIT,
                    "offset": offset,
                },
            )
            batch = response.get("data", [])
            if not batch:
                break

            collections.extend(batch)
            if len(batch) < DEFAULT_LIMIT:
                break
            offset += len(batch)

        return collections

    def collection_tree(self, collection_id: str) -> Any:
        response = self.post("collections.documents", {"id": collection_id})
        return response["data"]

    def export_document(self, document_id: str) -> str:
        response = self.post(
            "documents.export",
            {
                "id": document_id,
                "includeChildDocuments": False,
            },
        )
        markdown = response.get("data")
        if not isinstance(markdown, str):
            raise RuntimeError(f"Outline returned unexpected export payload for document {document_id}")
        return markdown


def collection_nodes(tree: Any) -> list[dict[str, Any]]:
    if isinstance(tree, list):
        return tree

    if isinstance(tree, dict):
        children = tree.get("children") or []
        if isinstance(children, list):
            return children

    raise RuntimeError(f"Unexpected collection tree payload: {type(tree).__name__}")


def write_text_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(ensure_trailing_newline(content), encoding="utf-8")


def write_json_file(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{json.dumps(payload, indent=2, sort_keys=True)}\n", encoding="utf-8")


def relative_doc_link(target: Path, base: Path) -> str:
    return os.path.relpath(target, start=base.parent).replace(os.sep, "/")


def normalize_theme_label(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def clean_markdown_value(value: str) -> str:
    cleaned = value.strip()
    while len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {"`", "*", "_"}:
        cleaned = cleaned[1:-1].strip()
    return cleaned


def is_valid_color_value(value: str) -> bool:
    return bool(
        re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value)
        or re.fullmatch(r"(?:rgb|hsl)a?\([^()]+\)", value, flags=re.IGNORECASE)
    )


def extract_theme_pairs(markdown_text: str) -> list[tuple[str, str]]:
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


def parse_theme_tokens(markdown_text: str) -> dict[str, str]:
    tokens = dict(DEFAULT_THEME_TOKENS)

    for raw_label, raw_value in extract_theme_pairs(markdown_text):
        token_name = THEME_LABEL_MAP.get(normalize_theme_label(raw_label))
        if not token_name:
            continue

        value = clean_markdown_value(raw_value)
        if not value:
            continue

        if token_name in COLOR_TOKEN_NAMES:
            if is_valid_color_value(value):
                tokens[token_name] = value
            continue

        tokens[token_name] = value.strip().strip('"').strip("'")

    return tokens


def css_font_stack(font_name: str, fallback_family: str) -> str:
    cleaned = font_name.strip()
    if not cleaned:
        return fallback_family

    if "," in cleaned:
        return cleaned

    if cleaned.lower() in GENERIC_FONT_FAMILIES:
        return cleaned

    escaped = cleaned.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}", {fallback_family}'


def google_font_query(font_name: str) -> str | None:
    cleaned = font_name.strip()
    if not cleaned or "," in cleaned or cleaned.lower() in GENERIC_FONT_FAMILIES:
        return None

    if not re.fullmatch(r"[A-Za-z0-9 ]+", cleaned):
        return None

    return f"family={cleaned.replace(' ', '+')}:wght@400;500;700"


def build_admin_theme_css(tokens: dict[str, str], source_document: str, synced_at: str) -> str:
    font_queries = []
    for token_name in ("heading_font", "body_font", "mono_font"):
        query = google_font_query(tokens[token_name])
        if query and query not in font_queries:
            font_queries.append(query)

    lines = [
        "/* Generated from Outline Brand Basics. Do not edit by hand. */",
        f"/* Source: {source_document} */",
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
            f"  --brand-heading-font: {css_font_stack(tokens['heading_font'], 'sans-serif')};",
            f"  --brand-body-font: {css_font_stack(tokens['body_font'], 'sans-serif')};",
            f"  --brand-mono-font: {css_font_stack(tokens['mono_font'], 'monospace')};",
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


def sync_brand_theme_artifacts(
    repo_root: Path,
    output_dir: Path,
    synced_at: str,
) -> dict[str, str] | None:
    brand_doc_path = output_dir / BRAND_DOC_RELATIVE_PATH
    if not brand_doc_path.exists():
        return None

    tokens = parse_theme_tokens(brand_doc_path.read_text(encoding="utf-8"))
    source_document = str(brand_doc_path.relative_to(repo_root)).replace(os.sep, "/")

    theme_json_path = repo_root / BRAND_THEME_JSON_RELATIVE_PATH
    theme_css_path = repo_root / ADMIN_THEME_CSS_RELATIVE_PATH

    write_json_file(
        theme_json_path,
        {
            "sourceDocument": source_document,
            "syncedAt": synced_at,
            "tokens": tokens,
        },
    )
    write_text_file(
        theme_css_path,
        build_admin_theme_css(tokens, source_document, synced_at),
    )

    return {
        "css": str(theme_css_path.relative_to(repo_root)).replace(os.sep, "/"),
        "json": str(theme_json_path.relative_to(repo_root)).replace(os.sep, "/"),
    }


def build_collection_readme(collection: dict[str, Any], top_level_docs: list[dict[str, str]]) -> str:
    lines = [
        f"# {collection['name']}",
        "",
        "This collection is mirrored automatically from Outline.",
        "Outline remains the source of truth.",
        "",
    ]

    description = (collection.get("description") or "").strip()
    if description:
        lines.extend([description, ""])

    if top_level_docs:
        lines.extend(["## Documents", ""])
        for doc in top_level_docs:
            lines.append(f"- [{doc['title']}]({doc['href']})")
        lines.append("")

    return "\n".join(lines)


def build_root_readme(collections: list[dict[str, str]], synced_at: str) -> str:
    lines = [
        "# Outline Mirror",
        "",
        "This directory is generated from docs.zaadcore.cloud.",
        "Do not edit it by hand.",
        "Outline remains the source of truth.",
        "",
        f"Last sync: {synced_at}",
        "",
    ]

    if collections:
        lines.extend(["## Collections", ""])
        for collection in collections:
            lines.append(f"- [{collection['name']}]({collection['href']})")
        lines.append("")

    return "\n".join(lines)


def mirror_document_tree(
    client: OutlineClient,
    nodes: list[dict[str, Any]],
    parent_dir: Path,
    manifest_documents: list[dict[str, Any]],
    collection_name: str,
) -> list[dict[str, str]]:
    used_slugs: Counter[str] = Counter()
    top_level_docs: list[dict[str, str]] = []

    def walk(current_nodes: list[dict[str, Any]], current_dir: Path, breadcrumbs: list[str]) -> None:
        sibling_slugs: Counter[str] = Counter()

        for node in current_nodes:
            title = node.get("title") or "Untitled"
            document_id = node["id"]
            directory_name = unique_slug(title, document_id, sibling_slugs)
            document_dir = current_dir / directory_name
            document_dir.mkdir(parents=True, exist_ok=True)

            markdown = client.export_document(document_id)
            markdown_path = document_dir / "README.md"
            write_text_file(markdown_path, markdown)

            manifest_documents.append(
                {
                    "breadcrumbs": breadcrumbs + [title],
                    "collection": collection_name,
                    "id": document_id,
                    "path": str(markdown_path.relative_to(parent_dir.parent)).replace(os.sep, "/"),
                    "title": title,
                    "url": node.get("url"),
                }
            )

            if current_dir == parent_dir:
                top_level_docs.append(
                    {
                        "title": title,
                        "href": relative_doc_link(markdown_path, parent_dir / "README.md"),
                    }
                )

            children = node.get("children") or []
            if children:
                walk(children, document_dir, breadcrumbs + [title])

    walk(nodes, parent_dir, [])
    return top_level_docs


def atomic_replace_directory(source_dir: Path, destination_dir: Path) -> None:
    backup_dir = destination_dir.parent / f".{destination_dir.name}.backup"

    if backup_dir.exists():
        shutil.rmtree(backup_dir)

    if destination_dir.exists():
        destination_dir.rename(backup_dir)

    source_dir.rename(destination_dir)

    if backup_dir.exists():
        shutil.rmtree(backup_dir)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Mirror Outline documents into repo Markdown.")
    parser.add_argument(
        "--repo-root",
        default=str(DEFAULT_REPO_ROOT),
        help="Absolute path to the repo root. Defaults to this script's parent repo.",
    )
    parser.add_argument(
        "--out-dir",
        default=os.environ.get("OUTLINE_REPO_MIRROR_DIR", str(DEFAULT_OUT_DIR)),
        help="Repo-relative output directory for the generated Markdown mirror.",
    )
    parser.add_argument(
        "--collections",
        default=os.environ.get("OUTLINE_REPO_MIRROR_COLLECTIONS", ""),
        help="Optional comma-separated collection names or ids to mirror. Blank mirrors all accessible collections.",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("OUTLINE_URL", ""),
        help="Outline base URL. Defaults to OUTLINE_URL.",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("OUTLINE_API_TOKEN", ""),
        help="Outline API token. Defaults to OUTLINE_API_TOKEN.",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="HTTP timeout for Outline API requests.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = Path(args.repo_root).expanduser().resolve()
    output_dir = (repo_root / args.out_dir).resolve()

    if not args.base_url:
        print("OUTLINE_URL is required.", file=sys.stderr)
        return 1

    if not args.token:
        print("OUTLINE_API_TOKEN is required.", file=sys.stderr)
        return 1

    client = OutlineClient(args.base_url, args.token, args.timeout_seconds)
    requested_collections = parse_collection_filters(args.collections)

    collections = client.list_collections()
    if requested_collections:
        collections = [
            collection
            for collection in collections
            if collection.get("id") in requested_collections
            or collection.get("name") in requested_collections
        ]

    collections.sort(key=lambda collection: (collection.get("name") or "").lower())

    temp_parent = output_dir.parent
    temp_dir = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}-", dir=temp_parent))
    manifest_documents: list[dict[str, Any]] = []
    collection_links: list[dict[str, str]] = []
    collection_slug_counts: Counter[str] = Counter()
    synced_at = datetime.now(timezone.utc).isoformat()
    theme_artifacts: dict[str, str] | None = None

    try:
        for collection in collections:
            collection_name = collection.get("name") or "Untitled collection"
            collection_slug = unique_slug(collection_name, collection["id"], collection_slug_counts)
            collection_dir = temp_dir / collection_slug
            collection_dir.mkdir(parents=True, exist_ok=True)

            tree = client.collection_tree(collection["id"])
            top_level_docs = mirror_document_tree(
                client,
                collection_nodes(tree),
                collection_dir,
                manifest_documents,
                collection_name,
            )

            write_text_file(
                collection_dir / "README.md",
                build_collection_readme(collection, top_level_docs),
            )
            write_json_file(
                collection_dir / ".outline-collection.json",
                {
                    "id": collection.get("id"),
                    "name": collection_name,
                    "url": collection.get("url"),
                },
            )
            collection_links.append(
                {
                    "href": f"./{collection_slug}/README.md",
                    "name": collection_name,
                }
            )

        write_text_file(temp_dir / "README.md", build_root_readme(collection_links, synced_at))
        write_json_file(
            temp_dir / ".outline-sync-manifest.json",
            {
                "collections": [
                    {
                        "id": collection.get("id"),
                        "name": collection.get("name"),
                        "url": collection.get("url"),
                    }
                    for collection in collections
                ],
                "documents": manifest_documents,
                "source": args.base_url,
                "syncedAt": synced_at,
            },
        )

        atomic_replace_directory(temp_dir, output_dir)
        theme_artifacts = sync_brand_theme_artifacts(repo_root, output_dir, synced_at)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    print(
        f"Mirrored {len(manifest_documents)} documents from {len(collections)} collections into {output_dir}"
    )
    if theme_artifacts:
        print(
            "Updated theme artifacts: "
            f"{theme_artifacts['json']} and {theme_artifacts['css']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
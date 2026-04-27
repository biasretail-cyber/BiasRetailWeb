#!/usr/bin/env python3

"""One-way mirror: Outline → repo Markdown + generator artifacts.

Outline is the source of truth. This script:
  1. Lists every accessible collection (or a filtered subset).
  2. Exports every document as Markdown.
  3. Writes them to `<out-dir>/<collection-slug>/<doc-slug>/README.md` atomically.
  4. Dispatches each mirrored doc through the `generators/` registry. A doc
     whose title matches a generator (e.g. "Brand Basics", "Clients Roster",
     "Pricing", "FAQ") gets converted into structured artifacts (JSON/CSS/etc)
     that downstream services consume.

If any generator raises GeneratorError the run aborts WITHOUT updating the
mirror — partner input that fails validation never half-ships.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import unicodedata
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import error, request

from generators import GeneratorError, run_generators


SCRIPT_PATH = Path(__file__).resolve()
DEFAULT_REPO_ROOT = SCRIPT_PATH.parents[3]
DEFAULT_OUT_DIR = Path("infra/hostinger/docs-site/mirror")
DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_LIMIT = 100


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
    return {item.strip() for item in raw_value.split(",") if item.strip()}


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
    mirror_root: Path,
) -> list[dict[str, str]]:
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
                    # Path relative to repo root, using the eventual (post-swap) mirror location
                    "path": str(markdown_path.relative_to(mirror_root.parent))
                    .replace(os.sep, "/"),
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
        help="Optional comma-separated collection names or ids to mirror.",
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
    # Ensure generators/ is importable whether script is invoked as file or module.
    sys.path.insert(0, str(SCRIPT_PATH.parent))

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
                output_dir,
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
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    print(
        f"Mirrored {len(manifest_documents)} documents from {len(collections)} collections into {output_dir}"
    )

    # Run generators against the now-committed mirror.
    try:
        generator_results = run_generators(
            repo_root=repo_root,
            mirror_dir=output_dir,
            manifest_documents=manifest_documents,
            synced_at=synced_at,
        )
    except GeneratorError as exc:
        print(f"Generator validation failed: {exc}", file=sys.stderr)
        return 2

    for result in generator_results:
        if result.written_paths:
            paths = ", ".join(
                str(path.relative_to(repo_root)).replace(os.sep, "/") for path in result.written_paths
            )
            print(f"Generator [{result.name}] wrote: {paths}")
        for warning in result.warnings:
            print(f"Generator [{result.name}] warning: {warning}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

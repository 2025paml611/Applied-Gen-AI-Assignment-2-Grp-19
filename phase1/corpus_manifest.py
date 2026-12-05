"""Build a content-unique manifest from the available corpus directories."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Iterable


CORPUS_DIR_NAMES = ("corpus", "raw_corpus", "public_rbi_archive")
SUPPORTED_EXTENSIONS = {".pdf", ".pptx"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_previous_inventory(repo_root: Path) -> list[dict]:
    canonical_path = repo_root / "data" / "corpus_inventory.json"
    downloaded_path = repo_root / "data" / "corpus_inventory_downloaded.json"
    path = canonical_path if canonical_path.exists() else downloaded_path
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig") as handle:
        inventory = json.load(handle)
    if not isinstance(inventory, list):
        raise ValueError(f"Expected a list in corpus inventory: {path}")
    if (
        path == canonical_path
        and inventory
        and "sha256" not in inventory[0]
        and downloaded_path.exists()
    ):
        with downloaded_path.open("r", encoding="utf-8-sig") as handle:
            inventory = json.load(handle)
        if not isinstance(inventory, list):
            raise ValueError(f"Expected a list in corpus inventory: {downloaded_path}")
    return inventory


def build_unique_document_manifest(
    repo_root: Path,
    golden_source_names: Iterable[str],
    previous_inventory: Iterable[dict],
) -> list[dict]:
    """Return one deterministic record per unique file content.

    Files are referenced in place; originals are not moved or modified. When
    different files share a basename, golden-set names keep their current
    `raw_corpus` representative and other records receive a hash suffix.
    """
    repo_root = repo_root.resolve()
    golden_names = {Path(name).name.casefold() for name in golden_source_names}
    previous_by_name = {
        str(row.get("filename", "")).casefold(): row
        for row in previous_inventory
        if row.get("filename")
    }
    source_manifest_path = repo_root / "data" / "rbi_public_source_manifest.json"
    verified_source_by_path = {}
    if source_manifest_path.exists():
        with source_manifest_path.open("r", encoding="utf-8") as handle:
            source_manifest = json.load(handle)
        verified_source_by_path = {
            row["path"]: row
            for row in source_manifest.get("documents", [])
            if row.get("path")
        }

    grouped: dict[str, list[dict]] = defaultdict(list)
    for directory_name in CORPUS_DIR_NAMES:
        corpus_dir = repo_root / "data" / directory_name
        if not corpus_dir.is_dir():
            continue
        for path in sorted(corpus_dir.iterdir(), key=lambda item: item.name.casefold()):
            if not path.is_file() or path.suffix.casefold() not in SUPPORTED_EXTENSIONS:
                continue
            grouped[sha256_file(path)].append(
                {
                    "path": path,
                    "root": directory_name,
                    "filename": path.name,
                }
            )

    def candidate_priority(candidate: dict) -> tuple[int, str, str]:
        name = candidate["filename"].casefold()
        if name in golden_names and candidate["root"] == "raw_corpus":
            priority = 0
        elif name in golden_names:
            priority = 1
        elif candidate["root"] == "corpus":
            priority = 2
        else:
            priority = 3
        return priority, name, candidate["path"].as_posix().casefold()

    ordered_groups = sorted(
        grouped.items(),
        key=lambda item: min(candidate_priority(candidate) for candidate in item[1]),
    )
    used_names: set[str] = set()
    records = []

    for digest, candidates in ordered_groups:
        candidates.sort(key=candidate_priority)
        representative = candidates[0]
        original_name = representative["filename"]
        doc_name = original_name
        if doc_name.casefold() in used_names:
            path = Path(original_name)
            doc_name = f"{path.stem}__sha256_{digest[:12]}{path.suffix}"
        if doc_name.casefold() in used_names:
            raise ValueError(f"Unable to create a unique document name for {original_name}")
        used_names.add(doc_name.casefold())

        source_metadata = (
            previous_by_name.get(original_name.casefold(), {})
            if representative["root"] == "corpus"
            else {}
        )
        relative_path = representative["path"].relative_to(repo_root).as_posix()
        verified_source = verified_source_by_path.get(relative_path, {})
        if representative["root"] == "public_rbi_archive" and not verified_source:
            raise ValueError(
                f"Public archive document lacks verified provenance metadata: {relative_path}"
            )
        if verified_source:
            source = verified_source["source"]
            source_kind = verified_source["source_kind"]
        elif representative["root"] == "raw_corpus" or (
            representative["root"] == "corpus"
            and representative["path"].suffix.casefold() == ".pptx"
        ):
            source = "Locally generated RBI-domain content; not an official RBI publication"
            source_kind = "generated"
        else:
            source = source_metadata.get("source", "RBI regulatory archive mirror")
            source_kind = "archive-mirror"

        records.append(
            {
                "doc_id": f"RBI_DOC_{digest[:16].upper()}",
                "filename": doc_name,
                "source_filename": original_name,
                "path": representative["path"].relative_to(repo_root).as_posix(),
                "format": representative["path"].suffix.lstrip(".").lower(),
                "source_root": representative["root"],
                "source_kind": source_kind,
                "source": source,
                "size_bytes": representative["path"].stat().st_size,
                "sha256": digest,
                "category": verified_source.get(
                    "category", source_metadata.get("category", "")
                ),
                "source_repository": verified_source.get("source_repository", ""),
                "source_revision": verified_source.get("source_revision", ""),
                "source_url": verified_source.get("source_url", ""),
                "source_license": verified_source.get("source_license", ""),
                "remote_path": verified_source.get("remote_path", ""),
                "aliases": [
                    {
                        "filename": candidate["filename"],
                        "path": candidate["path"].relative_to(repo_root).as_posix(),
                        "source_root": candidate["root"],
                    }
                    for candidate in candidates
                ],
            }
        )

    return records

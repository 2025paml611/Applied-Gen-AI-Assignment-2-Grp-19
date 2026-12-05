"""Acquire additional public RBI PDFs with pinned source and content hashes."""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
PUBLIC_DIR = DATA_DIR / "public_rbi_archive"
INVENTORY_FILE = DATA_DIR / "corpus_inventory.json"
SOURCE_MANIFEST = DATA_DIR / "rbi_public_source_manifest.json"

REPOSITORY = "imsovikde/rbi-regulatory-archive-1991-2026"
REVISION = "5badd34bad7e47408f1745f98e3da44aacec981b"
LICENSE = "CC0-1.0"
TARGET_REAL_DOCUMENTS = 119
YEARS = range(2020, 2027)
ARCHIVE_CATEGORIES = (
    "Circulars",
    "Draft-Notifications-Guidelines",
    "Master-Circulars",
    "Master-Directions",
    "Notifications",
)
CANDIDATE_CATEGORIES = {
    "Master-Directions": 15,
    "Master-Circulars": 10,
    "Circulars": 15,
    "Notifications": 10,
}
CANDIDATE_YEARS = {"2024", "2025"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def fetch_listing(folder: str) -> list[dict]:
    path = urllib.parse.quote(folder, safe="/")
    query = urllib.parse.urlencode({"recursive": "true", "limit": 1000})
    url = f"https://huggingface.co/api/datasets/{REPOSITORY}/tree/{REVISION}/{path}?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": "PartA-Corpus-Audit/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            rows = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return []
        raise RuntimeError(f"Archive listing failed for {folder}: HTTP {error.code}") from error
    if len(rows) >= 1000:
        raise RuntimeError(
            f"Archive listing reached the 1000-entry page limit for {folder}; "
            "refusing to select from an incomplete listing."
        )
    return [row for row in rows if row.get("path", "").lower().endswith(".pdf")]


def fetch_archive_listing() -> list[dict]:
    folders = [
        f"{category}/{year}"
        for category in ARCHIVE_CATEGORIES
        for year in YEARS
    ]
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(fetch_listing, folder): folder for folder in folders}
        for future in concurrent.futures.as_completed(futures):
            folder = futures[future]
            try:
                rows.extend(future.result())
            except Exception as error:
                raise RuntimeError(f"Unable to list public source folder {folder}") from error
    return rows


def archive_record(
    local_path: Path,
    digest: str,
    remote: dict,
) -> dict:
    remote_path = remote["path"]
    encoded_path = urllib.parse.quote(remote_path, safe="/")
    return {
        "doc_id": f"RBI_PUBLIC_{digest[:16].upper()}",
        "filename": local_path.name,
        "path": local_path.relative_to(REPO_ROOT).as_posix(),
        "sha256": digest,
        "size_bytes": local_path.stat().st_size,
        "source_kind": "archive-mirror",
        "source": "RBI regulatory archive, mirrored by Hugging Face",
        "category": remote_path.split("/", 1)[0],
        "source_repository": REPOSITORY,
        "source_revision": REVISION,
        "source_url": (
            f"https://huggingface.co/datasets/{REPOSITORY}/resolve/"
            f"{REVISION}/{encoded_path}"
        ),
        "source_license": LICENSE,
        "remote_path": remote_path,
    }


def candidate_name(remote_path: str, digest: str, used_names: set[str]) -> str:
    original_name = Path(remote_path).name
    safe_name = re.sub(r'[<>:"/\\|?*]', "_", original_name)
    if len(safe_name) > 180:
        suffix = Path(safe_name).suffix
        safe_name = f"{safe_name[:160 - len(suffix)]}{suffix}"
    if safe_name.casefold() in used_names:
        path = Path(safe_name)
        safe_name = f"{path.stem}__sha256_{digest[:12]}{path.suffix}"
    if safe_name.casefold() in used_names:
        raise ValueError(f"Unable to create a unique local name for {original_name}")
    return safe_name


def download_pdf(remote: dict, destination: Path, expected_digest: str) -> None:
    remote_path = urllib.parse.quote(remote["path"], safe="/")
    url = (
        f"https://huggingface.co/datasets/{REPOSITORY}/resolve/"
        f"{REVISION}/{remote_path}"
    )
    request = urllib.request.Request(url, headers={"User-Agent": "PartA-Corpus-Audit/1.0"})
    temporary_path = destination.with_name(f".{destination.name}.part")
    digest = hashlib.sha256()
    byte_count = 0
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            with temporary_path.open("wb") as handle:
                while True:
                    block = response.read(1024 * 1024)
                    if not block:
                        break
                    handle.write(block)
                    digest.update(block)
                    byte_count += len(block)
        if byte_count != int(remote["size"]):
            raise ValueError(
                f"Size mismatch for {remote['path']}: {byte_count} != {remote['size']}"
            )
        actual_digest = digest.hexdigest()
        if actual_digest != expected_digest:
            raise ValueError(
                f"SHA-256 mismatch for {remote['path']}: "
                f"{actual_digest} != {expected_digest}"
            )
        with temporary_path.open("rb") as handle:
            if not handle.read(8).lstrip().startswith(b"%PDF-"):
                raise ValueError(f"Downloaded source is not a PDF: {remote['path']}")
        temporary_path.replace(destination)
    except Exception:
        if temporary_path.exists():
            temporary_path.unlink()
        raise


def write_source_manifest(records: list[dict]) -> None:
    SOURCE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = SOURCE_MANIFEST.with_suffix(".json.tmp")
    temporary_path.write_text(
        json.dumps(
            {
                "repository": REPOSITORY,
                "revision": REVISION,
                "license": LICENSE,
                "documents": sorted(records, key=lambda row: row["sha256"]),
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(SOURCE_MANIFEST)


def main() -> None:
    with INVENTORY_FILE.open("r", encoding="utf-8") as handle:
        inventory = json.load(handle)
    archive_inventory = [
        row for row in inventory if row.get("source_kind") == "archive-mirror"
    ]
    archive_rows = fetch_archive_listing()

    by_name: dict[str, list[dict]] = {}
    by_digest: dict[str, dict] = {}
    for row in archive_rows:
        by_name.setdefault(Path(row["path"]).name.casefold(), []).append(row)
        digest = row.get("lfs", {}).get("oid")
        if digest:
            by_digest.setdefault(digest, row)

    verified: dict[str, dict] = {}
    for row in archive_inventory:
        local_path = REPO_ROOT / Path(row["path"])
        if not local_path.is_file():
            raise FileNotFoundError(f"Archive source file is missing: {local_path}")
        digest = sha256_file(local_path)
        if digest != row["sha256"]:
            raise ValueError(f"Inventory SHA-256 mismatch: {local_path}")
        matches = [
            item
            for item in by_name.get(Path(row["source_filename"]).name.casefold(), [])
            if item.get("lfs", {}).get("oid") == digest
        ]
        if not matches and digest in by_digest:
            matches = [by_digest[digest]]
        if len(matches) != 1:
            raise ValueError(
                f"Could not uniquely verify archive source for {row['filename']}"
            )
        verified[digest] = archive_record(local_path, digest, matches[0])

    if SOURCE_MANIFEST.exists():
        with SOURCE_MANIFEST.open("r", encoding="utf-8") as handle:
            previous_manifest = json.load(handle)
        for record in previous_manifest.get("documents", []):
            local_path = REPO_ROOT / Path(record["path"])
            if not local_path.is_file() or sha256_file(local_path) != record["sha256"]:
                raise ValueError(f"Previously acquired source file failed integrity check: {local_path}")
            remote = by_digest.get(record["sha256"])
            if remote is None:
                raise ValueError(f"Source SHA-256 is absent from pinned archive: {record['path']}")
            verified[record["sha256"]] = archive_record(
                local_path, record["sha256"], remote
            )

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    used_names = {path.name.casefold() for path in PUBLIC_DIR.glob("*.pdf")}
    for path in PUBLIC_DIR.glob("*.pdf"):
        digest = sha256_file(path)
        remote = by_digest.get(digest)
        if remote is None:
            raise ValueError(f"Unverified PDF in public archive directory: {path}")
        verified[digest] = archive_record(path, digest, remote)

    target = TARGET_REAL_DOCUMENTS
    needed = max(0, target - len(verified))
    existing_hashes = {row["sha256"] for row in inventory}
    existing_hashes.update(verified)
    candidates_by_category: dict[str, list[dict]] = {
        category: [] for category in CANDIDATE_CATEGORIES
    }
    for row in archive_rows:
        parts = row["path"].split("/")
        if len(parts) < 3 or parts[1] not in CANDIDATE_YEARS:
            continue
        category = parts[0]
        digest = row.get("lfs", {}).get("oid")
        if (
            category in candidates_by_category
            and digest
            and digest not in existing_hashes
            and int(row.get("size", 0)) >= 20_000
        ):
            candidates_by_category[category].append(row)

    for rows in candidates_by_category.values():
        rows.sort(key=lambda row: row["path"])
    selected = []
    selected_hashes = set(existing_hashes)
    for category, quota in CANDIDATE_CATEGORIES.items():
        count = 0
        for row in candidates_by_category[category]:
            digest = row["lfs"]["oid"]
            if digest in selected_hashes:
                continue
            selected.append(row)
            selected_hashes.add(digest)
            count += 1
            if count == quota or len(selected) == needed:
                break
        if len(selected) == needed:
            break

    if len(selected) < needed:
        remaining = sorted(
            (
                row
                for rows in candidates_by_category.values()
                for row in rows
                if row["lfs"]["oid"] not in selected_hashes
            ),
            key=lambda row: row["path"],
        )
        for row in remaining[: needed - len(selected)]:
            selected.append(row)
            selected_hashes.add(row["lfs"]["oid"])

    if len(selected) < needed:
        raise RuntimeError(
            f"Found only {len(selected)} new unique PDFs; need {needed} "
            f"to reach {target} verified documents."
        )

    for index, row in enumerate(selected, start=1):
        digest = row["lfs"]["oid"]
        filename = candidate_name(row["path"], digest, used_names)
        destination = PUBLIC_DIR / filename
        download_pdf(row, destination, digest)
        used_names.add(filename.casefold())
        verified[digest] = archive_record(destination, digest, row)
        print(f"[{index}/{len(selected)}] Verified {filename}")

    if len(verified) < target:
        raise RuntimeError(
            f"Only {len(verified)} verified documents available; minimum target is {target}."
        )
    write_source_manifest(list(verified.values()))
    print(f"Verified public RBI archive PDFs: {len(verified)}")
    print(f"New PDFs downloaded: {len(selected)}")
    print(f"Pinned source revision: {REVISION}")
    print(f"Source manifest: {SOURCE_MANIFEST.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()

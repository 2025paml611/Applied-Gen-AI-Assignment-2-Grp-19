"""Corpus loading and metadata utilities."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


def find_parsed_elements(repo_root: Path) -> Path:
    candidates = [
        repo_root / "data" / "parsed_elements.json",
        Path("data") / "parsed_elements.json",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Could not locate data/parsed_elements.json")


def load_corpus(
    repo_root: Path,
    source_kind: str | None = "archive-mirror",
) -> list[dict]:
    if source_kind not in (None, "archive-mirror", "generated"):
        raise ValueError(
            "source_kind must be 'archive-mirror', 'generated', or None"
        )

    path = find_parsed_elements(repo_root)
    with path.open("r", encoding="utf-8") as handle:
        elements = json.load(handle)

    cleaned = []
    for element in elements:
        if source_kind is not None and element.get("source_kind") != source_kind:
            continue
        content = str(element.get("content", "")).strip()
        if not content:
            continue
        item = dict(element)
        item["content"] = content
        item["modality"] = str(
            item.get("modality") or item.get("element_type") or "text"
        ).lower()
        item["page_or_slide"] = int(item.get("page_or_slide", 0) or 0)
        cleaned.append(item)

    if not cleaned:
        selected = source_kind if source_kind is not None else "all source kinds"
        raise ValueError(f"No non-empty parsed elements found for source_kind={selected!r}")

    return cleaned


def missing_golden_sources(cases: Iterable[dict], elements: Iterable[dict]) -> list[str]:
    available = {str(element.get("doc_name", "")) for element in elements}
    expected = {
        str(case.get("source_doc") or case.get("doc_name") or "")
        for case in cases
    }
    return sorted(name for name in expected if name and name not in available)


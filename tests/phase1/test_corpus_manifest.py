from __future__ import annotations

import json
from pathlib import Path

from phase1.corpus_manifest import build_unique_document_manifest


def test_manifest_collapses_identical_content_and_preserves_aliases(tmp_path: Path):
    corpus = tmp_path / "data" / "corpus"
    raw_corpus = tmp_path / "data" / "raw_corpus"
    corpus.mkdir(parents=True)
    raw_corpus.mkdir(parents=True)
    (corpus / "official.pdf").write_bytes(b"same document")
    (raw_corpus / "copy.pdf").write_bytes(b"same document")
    (raw_corpus / "other.pdf").write_bytes(b"different document")

    manifest = build_unique_document_manifest(tmp_path, [], [])

    assert len(manifest) == 2
    shared = next(record for record in manifest if record["size_bytes"] == len(b"same document"))
    assert shared["filename"] == "official.pdf"
    assert {alias["filename"] for alias in shared["aliases"]} == {
        "official.pdf",
        "copy.pdf",
    }


def test_manifest_keeps_golden_raw_filename_when_basename_conflicts(tmp_path: Path):
    corpus = tmp_path / "data" / "corpus"
    raw_corpus = tmp_path / "data" / "raw_corpus"
    corpus.mkdir(parents=True)
    raw_corpus.mkdir(parents=True)
    name = "RBI_Presentation_Test.pptx"
    (corpus / name).write_bytes(b"inventory-backed version")
    (raw_corpus / name).write_bytes(b"golden-set version")

    manifest = build_unique_document_manifest(tmp_path, [name], [])

    by_content = {record["source_root"]: record for record in manifest}
    assert by_content["raw_corpus"]["filename"] == name
    assert by_content["corpus"]["filename"].startswith("RBI_Presentation_Test__sha256_")


def test_manifest_attaches_pinned_public_source_metadata(tmp_path: Path):
    public_corpus = tmp_path / "data" / "public_rbi_archive"
    public_corpus.mkdir(parents=True)
    path = public_corpus / "public_notice.pdf"
    path.write_bytes(b"public PDF content")
    (tmp_path / "data" / "rbi_public_source_manifest.json").write_text(
        json.dumps(
            {
                "documents": [
                    {
                        "path": "data/public_rbi_archive/public_notice.pdf",
                        "source": "RBI archive mirror",
                        "source_kind": "archive-mirror",
                        "source_url": "https://example.test/public_notice.pdf",
                        "source_revision": "pinned-revision",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    manifest = build_unique_document_manifest(tmp_path, [], [])

    assert len(manifest) == 1
    assert manifest[0]["source_kind"] == "archive-mirror"
    assert manifest[0]["source_url"] == "https://example.test/public_notice.pdf"
    assert manifest[0]["source_revision"] == "pinned-revision"

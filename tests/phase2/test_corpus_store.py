import json

import pytest

from phase2.corpus_store import load_corpus, missing_golden_sources


def test_load_corpus_filters_source_kind_and_allows_explicit_union(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "parsed_elements.json").write_text(
        json.dumps(
            [
                {
                    "doc_name": "public.pdf",
                    "source_kind": "archive-mirror",
                    "element_type": "table",
                    "content": "public text",
                },
                {
                    "doc_name": "synthetic.pdf",
                    "source_kind": "generated",
                    "content": "supplemental text",
                },
            ]
        ),
        encoding="utf-8",
    )

    public = load_corpus(tmp_path)
    all_sources = load_corpus(tmp_path, source_kind=None)

    assert [item["doc_name"] for item in public] == ["public.pdf"]
    assert public[0]["modality"] == "table"
    assert {item["doc_name"] for item in all_sources} == {
        "public.pdf",
        "synthetic.pdf",
    }


def test_load_corpus_rejects_unknown_source_kind(tmp_path):
    with pytest.raises(ValueError, match="source_kind must be"):
        load_corpus(tmp_path, source_kind="unknown")


def test_missing_golden_sources_identifies_documents_outside_selected_corpus():
    cases = [{"source_doc": "missing.pdf"}, {"source_doc": "present.pdf"}]
    elements = [{"doc_name": "present.pdf"}]

    assert missing_golden_sources(cases, elements) == ["missing.pdf"]

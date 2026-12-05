import json
from pathlib import Path

from phase4.validate_golden_set import validate_golden_set


def _write_json(path: Path, value: object) -> Path:
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def test_golden_validation_checks_selected_source_and_modality(tmp_path: Path):
    golden_path = _write_json(
        tmp_path / "golden.json",
        [
            {
                "id": "public-table",
                "question": "What is the threshold?",
                "ground_truth_answer": "60%.",
                "modality": "table",
                "source_doc": "public.pdf",
                "page_or_slide": 4,
            }
        ],
    )
    parsed_path = _write_json(
        tmp_path / "parsed.json",
        [
            {
                "doc_name": "public.pdf",
                "page_or_slide": 4,
                "element_type": "table",
                "source_kind": "archive-mirror",
            },
            {
                "doc_name": "supplemental.pdf",
                "page_or_slide": 4,
                "element_type": "text",
                "source_kind": "generated",
            },
        ],
    )

    result = validate_golden_set(
        golden_path,
        parsed_path,
        source_kind="archive-mirror",
    )

    assert result["valid"] is True
    assert result["valid_cases"] == 1


def test_golden_validation_rejects_wrong_modality_or_source_kind(tmp_path: Path):
    golden_path = _write_json(
        tmp_path / "golden.json",
        [
            {
                "id": "wrong-modality",
                "question": "What is stated?",
                "ground_truth_answer": "A value.",
                "modality": "table",
                "source_doc": "public.pdf",
                "page_or_slide": 4,
            },
            {
                "id": "wrong-source-kind",
                "question": "What is stated?",
                "ground_truth_answer": "A value.",
                "modality": "text",
                "source_doc": "supplemental.pdf",
                "page_or_slide": 4,
            },
        ],
    )
    parsed_path = _write_json(
        tmp_path / "parsed.json",
        [
            {
                "doc_name": "public.pdf",
                "page_or_slide": 4,
                "element_type": "text",
                "source_kind": "archive-mirror",
            },
            {
                "doc_name": "supplemental.pdf",
                "page_or_slide": 4,
                "element_type": "text",
                "source_kind": "generated",
            },
        ],
    )

    result = validate_golden_set(
        golden_path,
        parsed_path,
        source_kind="archive-mirror",
    )
    errors = {case["id"]: case["errors"] for case in result["invalid_cases"]}

    assert result["valid"] is False
    assert any("source modality 'table' not found" in error for error in errors["wrong-modality"])
    assert any("source document not found" in error for error in errors["wrong-source-kind"])

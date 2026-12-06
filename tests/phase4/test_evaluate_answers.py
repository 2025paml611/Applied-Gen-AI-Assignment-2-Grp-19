from __future__ import annotations

import csv
from pathlib import Path
from types import SimpleNamespace

import pytest

from phase4.evaluate_answers import (
    _select_cases,
    aggregate_answer_metrics,
    run_answer_cases,
    token_f1,
)


class FakePipeline:
    def answer(self, question: str, top_k: int):
        assert question == "What is the loan APR?"
        assert top_k == 3
        return SimpleNamespace(
            answer="The APR is 8%. [Source: RBI.pdf, Page/Slide: 7]",
            output_guardrail={"status": "PASSED", "citations_found": [("RBI.pdf", "7")]},
            generation=SimpleNamespace(
                prompt_tokens=30,
                completion_tokens=12,
                total_duration_ms=45.0,
            ),
        )


def test_token_f1_excludes_source_citation_metadata():
    answer = "Show the APR and loan tenor. [Source: RBI.pdf, Page/Slide: 7]"

    assert token_f1(answer, "Show APR and loan tenor.") == 1.0


def test_case_id_selection_preserves_order_and_rejects_unknown_ids():
    cases = [{"id": "case-1"}, {"id": "case-2"}, {"id": "case-3"}]

    assert _select_cases(cases, ["case-3", "case-1"], None) == [
        {"id": "case-3"},
        {"id": "case-1"},
    ]
    with pytest.raises(ValueError, match="not present"):
        _select_cases(cases, ["unknown"], None)


def test_answer_metrics_keep_unmeasured_quality_metrics_explicit():
    metrics = aggregate_answer_metrics(
        [
            {
                "status": "RUN",
                "token_f1": 0.8,
                "output_guardrail_status": "PASSED",
                "generation_latency_ms": 100.0,
                "end_to_end_latency_ms": 125.0,
                "prompt_tokens": 200,
                "completion_tokens": 40,
            },
            {
                "status": "ERROR",
                "token_f1": None,
                "output_guardrail_status": "",
                "generation_latency_ms": None,
                "end_to_end_latency_ms": None,
                "prompt_tokens": None,
                "completion_tokens": None,
            },
        ]
    )

    assert metrics["status"] == "PARTIAL"
    assert metrics["correctness_token_f1_mean"] == 0.8
    assert metrics["citation_accuracy"]["rate"] == 1.0
    assert metrics["faithfulness"]["status"] == "NOT_ASSESSED"
    assert metrics["answer_consistency"]["status"] == "NOT_RUN"
    assert metrics["error_count"] == 1


def test_answer_case_results_are_written_incrementally(tmp_path: Path):
    results_path = tmp_path / "answer_results.csv"
    rows = run_answer_cases(
        FakePipeline(),
        [
            {
                "id": "case-1",
                "question": "What is the loan APR?",
                "ground_truth_answer": "The APR is 8%.",
            }
        ],
        {"case-1": "heldout"},
        top_k=3,
        results_path=results_path,
    )

    with results_path.open(newline="", encoding="utf-8") as handle:
        saved_rows = list(csv.DictReader(handle))

    assert rows[0]["status"] == "RUN"
    assert saved_rows[0]["id"] == "case-1"
    assert saved_rows[0]["split"] == "heldout"


def test_case_timeout_is_recorded_and_does_not_abort_the_batch(tmp_path: Path):
    class TimeoutPipeline:
        def answer(self, question: str, top_k: int):
            raise TimeoutError("Ollama request exceeded the timeout")

    case = {
        "id": "slow-case",
        "question": "What is the loan APR?",
        "ground_truth_answer": "The APR is 8%.",
    }
    results_path = tmp_path / "answer_results.csv"
    rows = run_answer_cases(
        TimeoutPipeline(),
        [case],
        {"slow-case": "heldout"},
        top_k=3,
        results_path=results_path,
    )

    assert rows[0]["status"] == "ERROR"
    assert "Ollama request exceeded the timeout" in rows[0]["error"]
    assert results_path.exists()

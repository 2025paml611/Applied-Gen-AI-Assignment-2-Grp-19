"""Run local LLM answer evaluation without changing retrieval-only artifacts."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from phase2.corpus_store import missing_golden_sources
from phase2.retrieval_engine import RetrievalEngine
from phase3.answer_pipeline import (
    ANSWER_PIPELINE_VERSION,
    CITATION_MODE,
    PROMPT_VARIANTS,
    AnswerPipeline,
)
from phase3.ollama_backend import OllamaBackend
from phase3.self_improving_loop import PromptOptimizer
from phase4.evaluate import percentile
from phase4.evaluate import load_json


def _tokens(text: str) -> list[str]:
    text_without_citations = re.sub(r"\[(?:Source|Document):[^\]]+\]", " ", text)
    return [
        token
        for token in re.findall(r"\w+", text_without_citations.casefold())
        if token not in {"a", "an", "the"}
    ]


def token_f1(prediction: str, reference: str) -> float:
    """Return multiset token F1; this is lexical overlap, not semantic judging."""
    predicted_tokens = _tokens(prediction)
    reference_tokens = _tokens(reference)
    if not predicted_tokens or not reference_tokens:
        return float(predicted_tokens == reference_tokens)

    overlap = sum((Counter(predicted_tokens) & Counter(reference_tokens)).values())
    precision = overlap / len(predicted_tokens)
    recall = overlap / len(reference_tokens)
    return 2 * precision * recall / (precision + recall) if overlap else 0.0


def _case_row(
    case: dict[str, Any],
    split: str,
    status: str,
    **values: Any,
) -> dict[str, Any]:
    row = {
        "id": str(case.get("id") or ""),
        "split": split,
        "modality": str(case.get("modality") or ""),
        "question": str(case.get("question") or ""),
        "reference_answer": str(case.get("ground_truth_answer") or ""),
        "status": status,
        "answer": "",
        "token_f1": None,
        "output_guardrail_status": "",
        "citations_found": "[]",
        "prompt_tokens": None,
        "completion_tokens": None,
        "generation_latency_ms": None,
        "end_to_end_latency_ms": None,
        "error": "",
    }
    row.update(values)
    return row


def run_answer_cases(
    pipeline: AnswerPipeline,
    cases: list[dict[str, Any]],
    split_by_id: dict[str, str],
    top_k: int,
    results_path: Path | None = None,
) -> list[dict[str, Any]]:
    rows = []

    def record(row: dict[str, Any]) -> None:
        rows.append(row)
        if results_path is not None:
            _write_rows(results_path, rows)
        print(
            f"[{len(rows)}/{len(cases)}] {row['id']}: {row['status']}"
            + (f" ({row['error']})" if row["error"] else ""),
            flush=True,
        )

    for case in cases:
        case_id = str(case.get("id") or "")
        split = split_by_id.get(case_id, "full")
        started = time.perf_counter()
        try:
            result = pipeline.answer(str(case["question"]), top_k=top_k)
        except (RuntimeError, TimeoutError) as error:
            record(
                _case_row(
                    case,
                    split,
                    "ERROR",
                    end_to_end_latency_ms=round(
                        (time.perf_counter() - started) * 1000, 3
                    ),
                    error=f"{type(error).__name__}: {error}",
                )
            )
            continue

        record(
            _case_row(
                case,
                split,
                "RUN",
                answer=result.answer,
                token_f1=round(
                    token_f1(
                        result.answer,
                        str(case.get("ground_truth_answer") or ""),
                    ),
                    6,
                ),
                output_guardrail_status=str(
                    result.output_guardrail.get("status") or ""
                ),
                citations_found=json.dumps(
                    result.output_guardrail.get("citations_found", []),
                    ensure_ascii=False,
                ),
                prompt_tokens=result.generation.prompt_tokens,
                completion_tokens=result.generation.completion_tokens,
                generation_latency_ms=result.generation.total_duration_ms,
                end_to_end_latency_ms=round(
                    (time.perf_counter() - started) * 1000, 3
                ),
            )
        )
    return rows


def aggregate_answer_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    successful = [row for row in rows if row["status"] == "RUN"]
    token_f1_values = [float(row["token_f1"]) for row in successful]
    guardrail_passes = sum(
        row["output_guardrail_status"] in {"PASSED", "SAFE_REFUSAL"}
        for row in successful
    )
    valid_citation_cases = sum(
        row["output_guardrail_status"] == "PASSED" for row in successful
    )
    generation_latencies = [
        float(row["generation_latency_ms"])
        for row in successful
        if row["generation_latency_ms"] is not None
    ]
    end_to_end_latencies = [
        float(row["end_to_end_latency_ms"])
        for row in successful
        if row["end_to_end_latency_ms"] is not None
    ]
    prompt_tokens = [
        int(row["prompt_tokens"])
        for row in successful
        if row["prompt_tokens"] is not None
    ]
    completion_tokens = [
        int(row["completion_tokens"])
        for row in successful
        if row["completion_tokens"] is not None
    ]
    count = len(rows)

    return {
        "status": (
            "NOT_RUN"
            if not rows
            else "RUN"
            if len(successful) == count
            else "PARTIAL"
        ),
        "case_count": count,
        "successful_count": len(successful),
        "error_count": count - len(successful),
        "correctness_token_f1_mean": (
            round(sum(token_f1_values) / len(token_f1_values), 6)
            if token_f1_values
            else None
        ),
        "correctness_method": (
            "normalized multiset token F1 against the golden reference; "
            "lexical overlap, not a semantic judge"
        ),
        "output_guardrail_pass_rate": (
            round(guardrail_passes / len(successful), 6)
            if successful
            else None
        ),
        "output_guardrail_pass_count": guardrail_passes,
        "avg_prompt_tokens": (
            round(sum(prompt_tokens) / len(prompt_tokens), 2)
            if prompt_tokens
            else None
        ),
        "avg_completion_tokens": (
            round(sum(completion_tokens) / len(completion_tokens), 2)
            if completion_tokens
            else None
        ),
        "generation_latency_p50_ms": (
            round(percentile(generation_latencies, 50), 3)
            if generation_latencies
            else None
        ),
        "generation_latency_p95_ms": (
            round(percentile(generation_latencies, 95), 3)
            if generation_latencies
            else None
        ),
        "end_to_end_latency_p50_ms": (
            round(percentile(end_to_end_latencies, 50), 3)
            if end_to_end_latencies
            else None
        ),
        "end_to_end_latency_p95_ms": (
            round(percentile(end_to_end_latencies, 95), 3)
            if end_to_end_latencies
            else None
        ),
        "faithfulness": {
            "status": "NOT_ASSESSED",
            "reason": "No independent evidence-faithfulness judge is configured.",
        },
        "citation_accuracy": {
            "status": "MEASURED_BY_OUTPUT_GUARDRAIL",
            "rate": round(valid_citation_cases / len(successful), 6)
            if successful
            else None,
            "valid_citation_cases": valid_citation_cases,
        },
        "answer_consistency": {
            "status": "NOT_RUN",
            "reason": "This run generates one answer per case.",
        },
        "refusal_accuracy": {
            "status": "NOT_ASSESSED",
            "reason": "The public golden set does not label unanswerable cases.",
        },
    }


def _select_cases(
    cases: list[dict[str, Any]],
    case_ids: list[str] | None,
    limit: int | None,
) -> list[dict[str, Any]]:
    if case_ids is not None:
        cases_by_id = {str(case.get("id") or ""): case for case in cases}
        missing_case_ids = [case_id for case_id in case_ids if case_id not in cases_by_id]
        if missing_case_ids:
            raise ValueError(
                "case IDs are not present in the selected split: "
                + ", ".join(missing_case_ids)
            )
        return [cases_by_id[case_id] for case_id in case_ids]
    return cases[:limit] if limit is not None else cases


def _write_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = [
        "id",
        "split",
        "modality",
        "question",
        "reference_answer",
        "status",
        "answer",
        "token_f1",
        "output_guardrail_status",
        "citations_found",
        "prompt_tokens",
        "completion_tokens",
        "generation_latency_ms",
        "end_to_end_latency_ms",
        "error",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate local Ollama-generated answers on the public golden set"
    )
    parser.add_argument("--model", default="qwen2.5:3b")
    parser.add_argument(
        "--prompt-variant", choices=PROMPT_VARIANTS, default="jinja2"
    )
    parser.add_argument("--split", choices=("full", "heldout", "both"), default="both")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--max-output-tokens", type=int, default=1024)
    parser.add_argument("--timeout-seconds", type=float, default=600.0)
    parser.add_argument("--limit", type=int, help="Limit cases for a clearly partial smoke run")
    parser.add_argument(
        "--case-ids",
        nargs="+",
        help="Evaluate only these golden-set IDs and mark the run as partial",
    )
    parser.add_argument("--golden", type=Path, default=REPO_ROOT / "data" / "golden_set.json")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT
        / "artifacts"
        / "benchmarks"
        / "current"
        / "phase4_answers_qwen2_5_3b",
    )
    args = parser.parse_args()

    if args.top_k < 1:
        parser.error("--top-k must be at least 1")
    if args.max_output_tokens < 1:
        parser.error("--max-output-tokens must be at least 1")
    if args.timeout_seconds <= 0:
        parser.error("--timeout-seconds must be greater than zero")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.limit is not None and args.case_ids is not None:
        parser.error("--limit and --case-ids cannot be used together")
    if args.case_ids is not None and len(set(args.case_ids)) != len(args.case_ids):
        parser.error("--case-ids must not contain duplicates")

    golden_path = args.golden.resolve()
    full_cases = load_json(golden_path)
    heldout_cases = PromptOptimizer(str(golden_path)).test_set
    heldout_ids = {str(case.get("id") or "") for case in heldout_cases}

    if args.split == "heldout":
        selected_cases = heldout_cases
        split_by_id = {str(case.get("id") or ""): "heldout" for case in heldout_cases}
    elif args.split == "both":
        selected_cases = full_cases
        split_by_id = {
            str(case.get("id") or ""): (
                "heldout" if str(case.get("id") or "") in heldout_ids else "dev"
            )
            for case in full_cases
        }
    else:
        selected_cases = full_cases
        split_by_id = {str(case.get("id") or ""): "full" for case in full_cases}

    try:
        selected_cases = _select_cases(selected_cases, args.case_ids, args.limit)
    except ValueError as error:
        parser.error(str(error))

    engine = RetrievalEngine(REPO_ROOT, source_kind="archive-mirror")
    missing_sources = missing_golden_sources(full_cases, engine.elements)
    if missing_sources:
        parser.error(
            "golden-set documents are absent from source_kind='archive-mirror': "
            + ", ".join(missing_sources[:10])
        )

    output_dir = args.output_dir.resolve()
    retrieval_only_dir = (
        REPO_ROOT / "artifacts" / "benchmarks" / "current" / "phase4"
    ).resolve()
    if output_dir == retrieval_only_dir:
        parser.error(
            "answer results must use a separate output directory to preserve "
            "retrieval-only artifacts"
        )
    output_dir.mkdir(parents=True, exist_ok=True)

    backend = OllamaBackend(
        model=args.model,
        timeout_sec=args.timeout_seconds,
        max_output_tokens=args.max_output_tokens,
    )
    pipeline = AnswerPipeline(
        engine,
        backend,
        prompt_variant=args.prompt_variant,
    )
    rows = run_answer_cases(
        pipeline,
        selected_cases,
        split_by_id,
        args.top_k,
        results_path=output_dir / "answer_results.csv",
    )

    if args.split == "both":
        full_metrics = aggregate_answer_metrics(rows)
        heldout_metrics = aggregate_answer_metrics(
            [row for row in rows if row["split"] == "heldout"]
        )
    elif args.split == "heldout":
        full_metrics = aggregate_answer_metrics([])
        heldout_metrics = aggregate_answer_metrics(rows)
    else:
        full_metrics = aggregate_answer_metrics(rows)
        heldout_metrics = aggregate_answer_metrics([])

    if args.limit is not None or args.case_ids is not None:
        if full_metrics["status"] != "NOT_RUN":
            full_metrics["status"] = "PARTIAL"
        if heldout_metrics["status"] != "NOT_RUN":
            heldout_metrics["status"] = "PARTIAL"

    metrics = {
        "backend": "ollama",
        "model": args.model,
        "prompt_variant": args.prompt_variant,
        "answer_pipeline_version": ANSWER_PIPELINE_VERSION,
        "citation_mode": CITATION_MODE,
        "top_k": args.top_k,
        "max_output_tokens": args.max_output_tokens,
        "temperature": 0.0,
        "max_chars_per_result": 700,
        "timeout_seconds": args.timeout_seconds,
        "limited_run": args.limit is not None or args.case_ids is not None,
        "full": full_metrics,
        "heldout": heldout_metrics,
    }
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "backend": "ollama",
        "model": args.model,
        "prompt_variant": args.prompt_variant,
        "answer_pipeline_version": ANSWER_PIPELINE_VERSION,
        "citation_mode": CITATION_MODE,
        "split": args.split,
        "selected_case_count": len(selected_cases),
        "full_case_count": len(full_cases),
        "heldout_case_count": len(heldout_cases),
        "limit": args.limit,
        "case_ids": args.case_ids,
        "top_k": args.top_k,
        "max_output_tokens": args.max_output_tokens,
        "temperature": 0.0,
        "max_chars_per_result": 700,
        "timeout_seconds": args.timeout_seconds,
        "source_kind": "archive-mirror",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "correctness_method": metrics["full"]["correctness_method"]
        if metrics["full"]["status"] != "NOT_RUN"
        else metrics["heldout"]["correctness_method"],
        "faithfulness_claim": "NOT_ASSESSED: no independent judge configured",
    }

    _write_rows(output_dir / "answer_results.csv", rows)
    (output_dir / "answer_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (output_dir / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Answer results: {len(rows)} cases in {output_dir}")
    print(f"Full correctness token F1: {full_metrics['correctness_token_f1_mean']}")
    print(
        "Held-out correctness token F1: "
        f"{heldout_metrics['correctness_token_f1_mean']}"
    )
    print(
        "Note: faithfulness and answer consistency are explicitly not assessed "
        "in this single-generation run."
    )
    for row in rows:
        if row["status"] == "ERROR":
            print(f"Failed {row['id']}: {row['error']}", file=sys.stderr)
    return 0 if all(row["status"] == "RUN" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())

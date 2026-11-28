# Phase 4 Retrieval-Only Evaluation

## Hit definition
A hit is defined exactly as in `phase2/run_demo.py`: the retrieved result's `doc_name` equals the golden case's source document and `page_or_slide` equals the golden case's source page/slide.

## Case counts

| Split | Total | Text | Table | Image |
|---|---:|---:|---:|---:|
| Full | 35 | 13 | 12 | 10 |
| Held-out | 11 | 2 | 6 | 3 |

## Retrieval metrics

| Split | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| Full | 0.314286 | 0.914286 | 0.914286 | 0.543810 | 0.637018 |
| Held-out | 0.272727 | 0.909091 | 0.909091 | 0.522727 | 0.620315 |

## Phase 2 baseline sanity check

| Metric | Recorded Phase 2 | Current full run | Status |
|---|---:|---:|---|
| Recall@10 | 0.942857 | 0.914286 | DIFFER |
| MRR | 0.689320 | 0.543810 | DIFFER |

The values differ. No forced adjustment was applied; compare corpus state, environment, and ranking/benchmark code.

## E3: Text-only vs full multimodal
**Full** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 0, ties 35, losses 0; exact two-sided sign-test p=n/a (no non-tied pairs) (n=0 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 13 | 0 | 13 | 0 |
| table | 12 | 0 | 12 | 0 |
| image | 10 | 0 | 10 | 0 |
Config (c) category coverage: 0/35 usable cases; fallback for remaining cases: no category filter; full-multimodal behavior.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 0.914286 (n=35) | 0.543810 (n=35) |
| full_multimodal | doc_page | 0.914286 (n=35) | 0.543810 (n=35) |
| multimodal_metadata_filtered | doc_page | 0.914286 (n=35) | 0.543810 (n=35) |
| text_only | doc_page_modality | 0.342857 (n=35) | 0.227143 (n=35) |
| full_multimodal | doc_page_modality | 0.342857 (n=35) | 0.227143 (n=35) |
| multimodal_metadata_filtered | doc_page_modality | 0.342857 (n=35) | 0.227143 (n=35) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.
**Heldout** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 0, ties 11, losses 0; exact two-sided sign-test p=n/a (no non-tied pairs) (n=0 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 2 | 0 | 2 | 0 |
| table | 6 | 0 | 6 | 0 |
| image | 3 | 0 | 3 | 0 |
Config (c) category coverage: 0/11 usable cases; fallback for remaining cases: no category filter; full-multimodal behavior.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 0.909091 (n=11) | 0.522727 (n=11) |
| full_multimodal | doc_page | 0.909091 (n=11) | 0.522727 (n=11) |
| multimodal_metadata_filtered | doc_page | 0.909091 (n=11) | 0.522727 (n=11) |
| text_only | doc_page_modality | 0.181818 (n=11) | 0.121212 (n=11) |
| full_multimodal | doc_page_modality | 0.181818 (n=11) | 0.121212 (n=11) |
| multimodal_metadata_filtered | doc_page_modality | 0.181818 (n=11) | 0.121212 (n=11) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.

## E6: Retrieval Non-functional Evaluation
**Full** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 1.232 ms, P95 1.523 ms; phase2-equivalent warm P50 1.188 ms, P95 1.383 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 560.486, median 562.000; naive top-3-document mean 423.200, median 428.000; ratio mean 1.515455, median 1.328395, min 0.760684, max 3.681481.
Guardrail overhead: P50 0.008 ms, P95 0.014 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 34/35 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.885714, MRR=0.521814 (n=35); seed_42: Recall@10=0.800000, MRR=0.337177 (n=35); seed_43: Recall@10=0.828571, MRR=0.364773 (n=35); seed_44: Recall@10=0.771429, MRR=0.300385 (n=35).
Maximum token ratio case: GS_033 = 3.681481 (497 context tokens / 135 naive tokens). Top-3 document size: RBI_Presentation_Payment_Vision_2025_Settlement.pptx (4 elements, 1096 text characters); RBI_012_Payment_Vision_2025_Settlement_Guidelines.pdf (1 elements, 85 text characters); RBI_042_Framework_for_Regulatory_Sandbox_Cohorts.pdf (1 elements, 91 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
**Heldout** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 1.209 ms, P95 1.838 ms; phase2-equivalent warm P50 1.138 ms, P95 1.575 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 543.818, median 518.000; naive top-3-document mean 370.818, median 403.000; ratio mean 1.759732, median 1.526055, min 0.798151, max 3.681481.
Guardrail overhead: P50 0.009 ms, P95 0.013 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 10/11 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.818182, MRR=0.327633 (n=11); seed_42: Recall@10=0.909091, MRR=0.379149 (n=11); seed_43: Recall@10=0.818182, MRR=0.347835 (n=11); seed_44: Recall@10=0.818182, MRR=0.252273 (n=11).
Maximum token ratio case: GS_033 = 3.681481 (497 context tokens / 135 naive tokens). Top-3 document size: RBI_Presentation_Payment_Vision_2025_Settlement.pptx (4 elements, 1096 text characters); RBI_012_Payment_Vision_2025_Settlement_Guidelines.pdf (1 elements, 85 text characters); RBI_042_Framework_for_Regulatory_Sandbox_Cohorts.pdf (1 elements, 91 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
Latency coverage: phase2/run_demo.py starts its timer immediately before `engine.search(..., use_memory=False, top_k=10)` and does not include engine construction or `format_context`; reranking is inside `search`. A cold engine search additionally includes TF-IDF/BM25 index construction only outside the Phase 2 timer, while that construction occurs when `RetrievalEngine` is created. The general E6 retrieval timer covers the same `search` span, plus fresh-engine searches also include engine construction in their loop; phase2-equivalent values below isolate the warm `search` span.
Phase 2 temp rerun on this machine (macOS-26.6.2-arm64-arm-64bit-Mach-O; CPU arm; Python 3.14.0): P50 1.190 ms, P95 1.520 ms.
Named timing runs: 23.592/31.416 ms was the direct temp-directory `phase2/run_demo.py` rerun performed earlier; 26.851/36.587 ms was the later temp rerun after verification changes. Both cover the same Phase 2 `run_demo.py` search-only span.
Committed Phase 2 baseline: P50 101.100 ms, P95 161.168 ms. The gap from the warm Phase 4 measurements is due to the timer span and machine/environment differences: the committed baseline records one Phase 2 `run_demo.py` search-only run per query, while Phase 4 also has fresh-engine loop timing that may include engine construction and warm-search timing with reranking. Neither timer includes `format_context`.
Answer consistency, answer-token count, and end-to-end latency are `NOT_RUN`: `no LLM backend` is configured.

## Answer-level metrics

| Metric | Status | Reason |
|---|---|---|
| Correctness | NOT_RUN | no LLM backend configured |
| Faithfulness | NOT_RUN | no LLM backend configured |
| Citation accuracy | NOT_RUN | no LLM backend configured |
| Refusal accuracy | NOT_RUN | no LLM backend configured |

No answer quality or LLM latency numbers are claimed in retrieval-only mode.

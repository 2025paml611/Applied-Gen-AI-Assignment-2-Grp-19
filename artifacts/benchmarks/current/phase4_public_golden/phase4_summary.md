# Phase 4 Retrieval-Only Evaluation

## Hit definition
A hit is defined exactly as in `phase2/run_demo.py`: the retrieved result's `doc_name` equals the golden case's source document and `page_or_slide` equals the golden case's source page/slide.

## Case counts

| Split | Total | Text | Table | Image |
|---|---:|---:|---:|---:|
| Full | 35 | 20 | 15 | 0 |
| Held-out | 11 | 6 | 5 | 0 |

## Retrieval metrics

| Split | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| Full | 0.400000 | 0.771429 | 0.857143 | 0.564558 | 0.636345 |
| Held-out | 0.363636 | 0.818182 | 0.909091 | 0.522727 | 0.616288 |

## Phase 2 baseline sanity check

| Metric | Recorded Phase 2 | Current full run | Status |
|---|---:|---:|---|
| Recall@10 | 0.942857 | 0.857143 | DIFFER |
| MRR | 0.689320 | 0.564558 | DIFFER |

The values differ. No forced adjustment was applied; compare corpus state, environment, and ranking/benchmark code.

## E3: Text-only vs full multimodal
**Full** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 4, ties 20, losses 11; exact two-sided sign-test p=0.118469 (n=15 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 20 | 0 | 13 | 7 |
| table | 15 | 4 | 7 | 4 |
| image | 0 | 0 | 0 | 0 |
Config (c) category coverage: 35/35 usable cases; fallback for remaining cases: category filter applied.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 0.942857 (n=35) | 0.587653 (n=35) |
| full_multimodal | doc_page | 0.857143 (n=35) | 0.564558 (n=35) |
| multimodal_metadata_filtered | doc_page | 0.000000 (n=35) | 0.000000 (n=35) |
| text_only | doc_page_modality | 0.542857 (n=35) | 0.357381 (n=35) |
| full_multimodal | doc_page_modality | 0.800000 (n=35) | 0.552653 (n=35) |
| multimodal_metadata_filtered | doc_page_modality | 0.000000 (n=35) | 0.000000 (n=35) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.
**Heldout** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 1, ties 7, losses 3; exact two-sided sign-test p=0.625 (n=4 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 6 | 0 | 5 | 1 |
| table | 5 | 1 | 2 | 2 |
| image | 0 | 0 | 0 | 0 |
Config (c) category coverage: 11/11 usable cases; fallback for remaining cases: category filter applied.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 0.909091 (n=11) | 0.590909 (n=11) |
| full_multimodal | doc_page | 0.909091 (n=11) | 0.522727 (n=11) |
| multimodal_metadata_filtered | doc_page | 0.000000 (n=11) | 0.000000 (n=11) |
| text_only | doc_page_modality | 0.454545 (n=11) | 0.325758 (n=11) |
| full_multimodal | doc_page_modality | 0.727273 (n=11) | 0.484848 (n=11) |
| multimodal_metadata_filtered | doc_page_modality | 0.000000 (n=11) | 0.000000 (n=11) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.

## E6: Retrieval Non-functional Evaluation
**Full** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 124.497 ms, P95 220.368 ms; phase2-equivalent warm P50 126.103 ms, P95 229.056 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 2720.829, median 2917.000; naive top-3-document mean 63500.543, median 38096.000; ratio mean 0.097089, median 0.093940, min 0.003627, max 0.240833.
Guardrail overhead: P50 0.022 ms, P95 0.033 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 34/35 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.857143, MRR=0.554841 (n=35); seed_42: Recall@10=0.714286, MRR=0.400476 (n=35); seed_43: Recall@10=0.657143, MRR=0.410159 (n=35); seed_44: Recall@10=0.742857, MRR=0.299762 (n=35).
Maximum token ratio case: GS_PUB_008 = 0.240833 (4026 context tokens / 16717 naive tokens). Top-3 document size: 2024-08-16_Circular_DoR.FIN.REC.35-03.10.124-2024-25_Review of Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017.pdf (16 elements, 25289 text characters); 2025-02-27_Circular_DNBR.(PD).090-03.10.124-2017-18_Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017 (Updated as on 27-02-2025).pdf (46 elements, 97660 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
**Heldout** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 158.310 ms, P95 280.236 ms; phase2-equivalent warm P50 113.773 ms, P95 171.307 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 2634.909, median 2722.000; naive top-3-document mean 45181.364, median 38096.000; ratio mean 0.103795, median 0.093940, min 0.015873, max 0.240833.
Guardrail overhead: P50 0.046 ms, P95 0.108 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 10/11 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.636364, MRR=0.354545 (n=11); seed_42: Recall@10=0.636364, MRR=0.240404 (n=11); seed_43: Recall@10=0.727273, MRR=0.329798 (n=11); seed_44: Recall@10=0.727273, MRR=0.385606 (n=11).
Maximum token ratio case: GS_PUB_008 = 0.240833 (4026 context tokens / 16717 naive tokens). Top-3 document size: 2024-08-16_Circular_DoR.FIN.REC.35-03.10.124-2024-25_Review of Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017.pdf (16 elements, 25289 text characters); 2025-02-27_Circular_DNBR.(PD).090-03.10.124-2017-18_Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017 (Updated as on 27-02-2025).pdf (46 elements, 97660 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
Latency coverage: phase2/run_demo.py starts its timer immediately before `engine.search(..., use_memory=False, top_k=10)` and does not include engine construction or `format_context`; reranking is inside `search`. A cold engine search additionally includes TF-IDF/BM25 index construction only outside the Phase 2 timer, while that construction occurs when `RetrievalEngine` is created. The general E6 retrieval timer covers the same warm `search` span; each fresh engine is constructed once per run outside the per-query timer. Phase2-equivalent values below also isolate warm `search`.
Phase 2 temp rerun on this machine (Windows-11-10.0.26300-SP0; CPU Intel64 Family 6 Model 170 Stepping 4, GenuineIntel; Python 3.13.9): P50 128.729 ms, P95 211.692 ms.
Named timing runs: 23.592/31.416 ms was the direct temp-directory `phase2/run_demo.py` rerun performed earlier; 26.851/36.587 ms was the later temp rerun after verification changes. Both cover the same Phase 2 `run_demo.py` search-only span.
Answer consistency, answer-token count, and end-to-end latency are `NOT_RUN`: `no LLM backend` is configured.

## Answer-level metrics

| Metric | Status | Reason |
|---|---|---|
| Correctness | NOT_RUN | no LLM backend configured |
| Faithfulness | NOT_RUN | no LLM backend configured |
| Citation accuracy | NOT_RUN | no LLM backend configured |
| Refusal accuracy | NOT_RUN | no LLM backend configured |

No answer quality or LLM latency numbers are claimed in retrieval-only mode.

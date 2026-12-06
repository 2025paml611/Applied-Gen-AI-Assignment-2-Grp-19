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
| Full | 0.400000 | 0.742857 | 0.885714 | 0.560306 | 0.638489 |
| Held-out | 0.363636 | 0.818182 | 1.000000 | 0.533333 | 0.643581 |

## Phase 2 baseline sanity check

| Metric | Recorded Phase 2 | Current full run | Status |
|---|---:|---:|---|
| Recall@10 | 0.942857 | 0.885714 | DIFFER |
| MRR | 0.689320 | 0.560306 | DIFFER |

The values differ. No forced adjustment was applied; compare corpus state, environment, and ranking/benchmark code.

## E3: Text-only vs full multimodal
**Full** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 4, ties 27, losses 4; exact two-sided sign-test p=1 (n=8 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 20 | 0 | 18 | 2 |
| table | 15 | 4 | 9 | 2 |
| image | 0 | 0 | 0 | 0 |
Config (c) category coverage: 35/35 usable cases; fallback for remaining cases: category filter applied.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 0.885714 (n=35) | 0.540986 (n=35) |
| full_multimodal | doc_page | 0.885714 (n=35) | 0.560306 (n=35) |
| multimodal_metadata_filtered | doc_page | 0.000000 (n=35) | 0.000000 (n=35) |
| text_only | doc_page_modality | 0.514286 (n=35) | 0.343129 (n=35) |
| full_multimodal | doc_page_modality | 0.771429 (n=35) | 0.529354 (n=35) |
| multimodal_metadata_filtered | doc_page_modality | 0.000000 (n=35) | 0.000000 (n=35) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.
**Heldout** — win/tie/loss compares per-case reciprocal rank: win when full-multimodal RR is greater, loss when it is lower, tie when equal (ties excluded from the sign test). Overall: wins 1, ties 9, losses 1; exact two-sided sign-test p=1 (n=2 excluding ties).
| Modality | n | Wins | Ties | Losses |
|---|---:|---:|---:|---:|
| text | 6 | 0 | 6 | 0 |
| table | 5 | 1 | 3 | 1 |
| image | 0 | 0 | 0 | 0 |
Config (c) category coverage: 11/11 usable cases; fallback for remaining cases: category filter applied.
Case-changing outcomes are listed in `e3_text_vs_multimodal.csv` with `record_type=pair`.
| Config | Hit definition | Recall@10 (n) | MRR (n) |
|---|---|---:|---:|
| text_only | doc_page | 1.000000 (n=11) | 0.537879 (n=11) |
| full_multimodal | doc_page | 1.000000 (n=11) | 0.533333 (n=11) |
| multimodal_metadata_filtered | doc_page | 0.000000 (n=11) | 0.000000 (n=11) |
| text_only | doc_page_modality | 0.545455 (n=11) | 0.343939 (n=11) |
| full_multimodal | doc_page_modality | 0.727273 (n=11) | 0.446212 (n=11) |
| multimodal_metadata_filtered | doc_page_modality | 0.000000 (n=11) | 0.000000 (n=11) |
Detailed per-modality metrics and n counts are reported in `e3_text_vs_multimodal.csv`.

## E6: Retrieval Non-functional Evaluation
**Full** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 7.305 ms, P95 40.742 ms; phase2-equivalent warm P50 26.343 ms, P95 51.944 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 2231.429, median 2321.000; naive top-3-document mean 57360.257, median 37283.000; ratio mean 0.081342, median 0.062254, min 0.004104, max 0.208829.
Guardrail overhead: P50 0.009 ms, P95 0.013 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 34/35 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.828571, MRR=0.537381 (n=35); seed_42: Recall@10=0.771429, MRR=0.420034 (n=35); seed_43: Recall@10=0.714286, MRR=0.378968 (n=35); seed_44: Recall@10=0.714286, MRR=0.353571 (n=35).
Maximum token ratio case: GS_PUB_007 = 0.208829 (3491 context tokens / 16717 naive tokens). Top-3 document size: 2024-08-16_Circular_DoR.FIN.REC.35-03.10.124-2024-25_Review of Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017.pdf (16 elements, 25289 text characters); 2025-02-27_Circular_DNBR.(PD).090-03.10.124-2017-18_Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017 (Updated as on 27-02-2025).pdf (46 elements, 97660 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
**Heldout** (5 runs per query): identical top-10 IDs/order: same engine 100.00%, fresh engine 100.00%; retrieval P50 7.342 ms, P95 47.576 ms; phase2-equivalent warm P50 28.848 ms, P95 40.153 ms.
Tokens (regex-word-v1:unicode_alphanumeric_groups): context mean 2095.909, median 2037.000; naive top-3-document mean 35857.455, median 38096.000; ratio mean 0.089799, median 0.072923, min 0.023321, max 0.202010.
Guardrail overhead: P50 0.009 ms, P95 0.017 ms; FR4 (<6 s): PASS. Timed checks ran: DoSProtection.check() and InputGuardrails.validate_input(); validate_input ran prompt-injection/domain-scope/PII checks.
Reused engine with `use_memory=True`: identical top-10 100.00% across 5 runs; memory changed ranking versus no-memory for 10/11 queries. Timed DoSProtection.check() calls blocked: 0; reasons: {}.
Memory-enabled Recall@10/MRR by query order: golden: Recall@10=0.727273, MRR=0.308333 (n=11); seed_42: Recall@10=0.636364, MRR=0.348485 (n=11); seed_43: Recall@10=0.454545, MRR=0.333333 (n=11); seed_44: Recall@10=0.727273, MRR=0.306061 (n=11).
Maximum token ratio case: GS_PUB_008 = 0.202010 (3377 context tokens / 16717 naive tokens). Top-3 document size: 2024-08-16_Circular_DoR.FIN.REC.35-03.10.124-2024-25_Review of Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017.pdf (16 elements, 25289 text characters); 2025-02-27_Circular_DNBR.(PD).090-03.10.124-2017-18_Master Direction - Non-Banking Financial Company - Peer to Peer Lending Platform (Reserve Bank) Directions, 2017 (Updated as on 27-02-2025).pdf (46 elements, 97660 text characters).
Memory initialization: each of the 5 memory consistency runs starts with `memory.clear()`; queries then accumulate prior turns within that run via `use_memory=True`. Each golden/shuffle memory-order evaluation creates a fresh engine and clears memory before the first query.
Query memory: disabled (`use_memory=False`) in the original reused-engine consistency runs; memory-active ranking: no; ranking-effect check: not applicable because memory was not active.
Latency coverage: phase2/run_demo.py starts its timer immediately before `engine.search(..., use_memory=False, top_k=10)` and does not include engine construction or `format_context`; reranking is inside `search`. A cold engine search additionally includes TF-IDF/BM25 index construction only outside the Phase 2 timer, while that construction occurs when `RetrievalEngine` is created. The general E6 retrieval timer covers the same warm `search` span; each fresh engine is constructed once per run outside the per-query timer. Phase2-equivalent values below also isolate warm `search`.
Phase 2 temp rerun on this machine (macOS-26.6.2-arm64-arm-64bit-Mach-O; CPU arm; Python 3.14.0): P50 27.641 ms, P95 44.828 ms.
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

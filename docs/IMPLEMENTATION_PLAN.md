# Part A Implementation Plan

## Goal and scope

Complete Assignment 2 Part A, the 12-mark group project: a reproducible multimodal document retrieval and grounded-answer workflow, evaluated against the assignment rubric. This plan tracks evidence and dependencies; it does not allocate work by member or treat planned results as completed results.

The official deliverables are the technical report, executable notebook or equivalent, corpus inventory and preprocessing record, HLD/LLD, golden-set and automatic-evaluation results, prompt/guardrail evidence, non-functional benchmark, group demonstration, contribution confirmations, and individual lessons learned.

## Working rules

- Complete phases in order where dependencies require it; do not claim a requirement complete until its evidence is checked into the repository.
- Preserve the golden set and source documents while establishing a consistent corpus inventory.
- Report measured results, including negative or inconclusive results. Do not reuse targets or heuristic scores as measurements.
- Keep secrets out of the repository. Record the model/backend and reproducibility details without recording credentials.
- Do not run `scripts/build_corpus.py` when preparing the rubric-counted corpus; it generates synthetic supplemental documents. Use `phase1/parse_corpus.py` to rebuild the inventory and parse existing source roots.
- Long-running commands will be provided one at a time for manual execution. Review their output before proceeding.

## Current baseline

Status reviewed on 2026-12-05:

- `data/corpus/` contains 102 PDF/PPTX files (92 PDFs and 10 PPTXs), and all 102 inventory paths resolve there. Those files have 79 unique SHA-256 contents; 23 entries are exact duplicate copies under different names.
- `data/raw_corpus/` contains 159 generated PDF/PPTX files (50 PDFs and 109 PPTXs), all with unique SHA-256 contents. The two directories have no byte-identical content in common, so their deduplicated union currently contains 238 unique file contents.
- Nine basenames occur in both roots with different content. The manifest builder retains both versions, assigning a deterministic hash suffix to the non-canonical filename; for golden-set citations, the `raw_corpus` version keeps its existing name.
- A pinned public RBI archive now has 119 byte-distinct PDFs. All 69 original archive candidates matched the source repository's exact LFS SHA-256; 50 more PDFs were downloaded and verified against that same pinned revision. The source manifest records an immutable Hugging Face URL, revision, remote path, and CC0-1.0 label for each document. The dataset describes these as untouched RBI source PDFs and says it syncs from RBI endpoints, but it is a mirror rather than a direct RBI URL.
- The rubric-counted candidate set is the 119 inventory entries labeled `archive-mirror`, stored across `data/corpus/` (69) and `data/public_rbi_archive/` (50), not the complete parser union. All 119 have distinct SHA-256 hashes verified against the pinned archive's LFS metadata. Filename-title normalization yields 113 title groups, with six titles appearing twice; even collapsing one file from each repeated-title pair leaves 113 groups. This remains above the 100-file threshold, while a final publication-identifier review is still needed before claiming 119 unique publication identities.
- The 169 locally generated files (50 PDFs and 119 PPTXs) remain supplemental/test-only and are excluded from the rubric count unless the instructor approves synthetic content.
- The current parser input is the three-root union of `data/corpus/`, `data/raw_corpus/`, and `data/public_rbi_archive/`: 288 byte-distinct files total (119 public-mirror PDFs plus 169 generated supplemental files).
- The refreshed inventory and parsed elements now cover all 288 files, each with `parse_status: parsed`: 4,962 PDF pages, 458 PPTX slides, and 7,788 parsed elements (5,420 text and 2,368 tables). The public subset has 4,912 pages and 2,199 tables. The parser emits zero image elements.
- A separate `pypdf` structure audit counted 2,429 embedded image objects across 108 public PDFs. These objects have not been extracted, classified as diagrams, or made searchable; this is not image-retrieval evidence. The previous 101 repeated placeholder flowchart elements were removed.
- `data/golden_set.json` has 35 public-source questions across 11 PDFs (20 text and 15 table). Source filenames, pages, and modalities have been checked against the archive-mirror parsed elements. It does not yet include image questions. The former generated-only set is preserved separately as `data/golden_set_generated.json`.
- Three malformed PDFs were recovered in memory without changing source files. The original parsed data and downloaded inventory are backed up.
- The prior full test suite passed (32 tests). The preserved untuned public-corpus Phase 4 baseline under `artifacts/benchmarks/current/phase4_public_golden/` measured Recall@10 of 0.857 for all 35 cases and 0.909 for the 11-case held-out split. A table-intent weighting experiment under `artifacts/benchmarks/current/phase4_public_golden_table_intent/` measured 0.943 and 0.909 respectively; full/held-out MRR changed from 0.565/0.523 to 0.610/0.583. Two full-set cases still miss their expected page; answer-level metrics remain `NOT_RUN` in those retrieval-only runs.
- The retrieval store now defaults to `archive-mirror`; `generated` and `all` are explicit alternatives. Phase 2 and Phase 4 reject golden sets whose source documents are absent from the selected subset, and benchmark metadata records the subset and corpus counts.
- The current retrieval implementation uses TF-IDF/BM25. A local Ollama generation backend and separate Phase 4 answer evaluator have been added. The final 35-case Qwen2.5:3b run measured token F1 0.5209 full / 0.5813 held out; citation source/page validation passed for 29/35 answers. One same-configuration repeat measured 88.6% exact answer agreement. The first independent faithfulness-judge attempt had 29/35 errors; faithfulness remains unverified pending a corrected judge-only run. Token F1 is lexical and repeat agreement is not semantic correctness.
- The Phase 4 report still has TODOs for failure causes, lessons, limitations, and sign-off material. The full technical report and demo materials are not yet evidenced.

These are repository observations, not a predicted grade. Recheck them when the relevant phase is completed.

## Project structure

Use one canonical location for each kind of project asset. Keep the existing `phase1`–`phase4` package names at the repository root for compatibility with the current notebook and imports; organize tests, scripts, documentation, and generated artifacts around them.

```text
.
|-- data/                       # Source corpus, parsed data, inventory, golden sets
|-- docs/
|   |-- figures/                # Architecture and report figures
|   `-- reports/                # Evaluation and final technical reports
|-- artifacts/
|   `-- benchmarks/
|       |-- current/            # Reproducible benchmark outputs
|       `-- archive/            # Superseded outputs retained for traceability
|-- notebooks/                  # Executable project notebook(s)
|-- phase1/                     # Corpus generation and ingestion
|-- phase2/                     # Retrieval, corpus store, and memory
|-- phase3/                     # Guardrails, prompts, and optimization
|-- phase4/                     # Evaluation and metrics
|-- scripts/                    # Repository-level entry points
|-- tests/
|   |-- fixtures/               # Small test documents
|   |-- phase1/
|   |-- phase2/
|   `-- phase4/
|-- README.md
`-- requirements.txt
```

Keep raw and processed data in their current `data/` paths during the first cleanup. Reorganize those only after Phase 1 establishes the authoritative corpus and every code/notebook reference is mapped. Do not delete superseded benchmark files; move them to the archive and retain provenance.

## Phases and completion gates

### Phase 0 — Repository organization and baseline

**Status: Structure updated; functional test suite pending**

- [x] Replace the member-by-member plan with this rubric- and phase-based plan.
- [x] Consolidate duplicate documentation, test, script, and benchmark-output locations while preserving notebook content and the assignment PDF.
- [x] Update path references and setup instructions to match the canonical structure.
- [x] Confirm no source data or historical benchmark output was lost.

**Gate:** the documented tree matches the repository, and imports/commands point to the canonical paths.

### Phase 1 — Corpus, preprocessing, and embedding (Anchor, A1; E1, E2)

**Status: 119 public PDFs hash-verified and all 288 inputs parsed; source filtering and public text/table golden-set validation are in place; publication review and image ingestion remain pending**

- [x] Parse the union of `data/corpus/`, `data/raw_corpus/`, and `data/public_rbi_archive/`, deduplicated by SHA-256; preserve source aliases and source-kind labels.
- [x] Implement deterministic unique-content manifest generation with collision-safe filenames and golden-source preference.
- [x] Add focused tests for duplicate-content collapse and same-name/different-content source handling.
- [x] Run the updated parser to create the 288-file union inventory and parsed elements. All 288 parse successfully; the active 35-case golden set now resolves to public sources.
- [x] Verify all 119 public archive PDF binaries against the pinned repository LFS SHA-256 values; record source revision, per-file URL, and license. The pinned mirror describes weekly synchronization with RBI endpoints.
- [x] Reach the minimum 100 byte-distinct public source files (119 PDFs); keep the 169 locally generated files supplemental and excluded from the rubric count unless approved.
- [ ] Review publication identifiers and near-duplicate versions to confirm semantic distinctness and suitability.
- [x] Rebuild parsed inventory/elements from the 288-file union and preserve source-kind labels.
- [x] Default retrieval/evaluation to `archive-mirror`; allow generated/all subsets only by explicit selection, reject golden sources missing from the selected subset, and record corpus provenance/counts in benchmark metadata.
- [x] Rebuild the golden set so its questions cite public documents and expected pages; retain the generated-only set separately for supplemental tests.
- [x] Validate each active golden question against the selected public source kind, exact source page, and declared modality.
- [ ] Add image-modality golden cases after genuine image/diagram extraction or OCR is implemented.
- [ ] Implement and validate genuine image/diagram extraction or OCR before claiming image-modality coverage.
- [x] Record ingestion counts: 288 byte-distinct files, 4,962 PDF pages, 458 slides, and 2,368 parsed tables; the public subset has 119 PDFs, 4,912 pages, and 2,199 tables. Twenty-three exact duplicate copies were collapsed; nine same-name/different-content versions were retained. A separate audit found 2,429 embedded image objects in 108 public PDFs, but none are extracted or validated as searchable diagrams.
- [ ] Document preprocessing, metadata, chunking, image/OCR handling, and embedding choices.
- [ ] Compare at least two chunking or embedding configurations using the same retrieval evaluation.
- [ ] Document target user, realistic use case, corpus suitability, and approval status.

**Gate:** reproducible ingestion statistics and an evidence-backed E2 comparison.

### Phase 2 — Retrieval, memory, and system design (A2, A3; E3, E4)

**Status: Public text/table retrieval and E3/E6 baselines are measured; a table-intent weighting change improves retrieval, while two exact-page misses, image coverage, and the remaining system-design evidence are pending**

- [ ] Document the actual retrieval/index design, metadata schema, memory behavior, and trade-offs against the assignment workflow.
- [x] Measure text-only versus full retrieval on the 35 public text/table questions. Recall@10 was 0.943 vs 0.857 respectively; metadata-filtered retrieval returned no hits. This does not establish image retrieval benefit.
- [x] Analyze the five untuned-baseline retrieval misses and document evidence-based causes in `docs/reports/public_retrieval_failure_analysis.md`. A table-intent weighting change was evaluated on the unchanged full and held-out sets: full Recall@10 improved from 0.857 to 0.943, held-out Recall@10 remained 0.909, and three of the five original misses now enter the top 10. `GS_PUB_004` and `GS_PUB_027` remain misses; this retrieval-only change does not establish answer quality.
- [ ] Add cited image examples only after image extraction is implemented.
- [ ] Demonstrate a multi-turn follow-up query and explain how memory changes retrieval.
- [ ] Complete HLD and LLD: ingestion/query flows, modules and interfaces, schemas, one-query sequence, and error handling.
- [ ] Map every FR/NFR constraint to a design decision and its verification evidence.

**Gate:** a reproducible retrieval comparison, follow-up transcript, and complete design artifacts.

### Phase 3 — Grounded generation, prompts, and guardrails (A5; FR3, FR4, FR5; E7, E8, E9, E10)

**Status: Retrieval metrics, repeated-run retrieval consistency, retrieval latency, token/context ratio, and guardrail overhead measured; image coverage and LLM answer evaluation remain incomplete**

- [ ] Configure an LLM backend safely and connect retrieval, context assembly, prompting, citations, and output validation into one runnable query path.
- [ ] Implement and test input/output guardrails and demonstrate how the metadata ontology affects prompt construction or routing.
- [ ] Compare zero-shot, f-string, three-shot, Jinja2, and ReAct or CREATE prompts on the same model and questions.
- [ ] Measure answer quality, input/output tokens, latency, and consistency for each variant.
- [ ] Run at least three genuine prompt-optimization iterations using a development split; report the selected prompt on a held-out split.
- [ ] Demonstrate the integrated workflow in the notebook or equivalent.

**Gate:** model-backed, reproducible end-to-end runs; no heuristic or retrieval-only result presented as answer-generation evidence.

### Phase 4 — Evaluation and non-functional evidence (A4; NFR1, NFR2; E5, E6)

**Status: Pending**

- [ ] Complete the hand-curated golden set across the required modalities. The current 35 cases cover public text/table evidence but have no image cases.
- [x] Measure retrieval metrics on the public text/table golden set; answer metrics remain unavailable without an LLM backend.
- [ ] Implement an automatic evaluation approach and compare its results with the golden set; discuss agreement and limits.
- [ ] Analyze at least three real failures, each with a cause and proposed fix.
- [x] Measure repeated-run retrieval consistency, retrieval-only P50/P95 latency, context tokens versus the naive top-three-document baseline, and input-guardrail overhead.
- [ ] Measure answer consistency and end-to-end P50/P95 latency after configuring an LLM backend.
- [ ] Report the scope of each timer and any unavailable or inconclusive result.

**Gate:** results are generated by the implementation, traceable to inputs/configuration, and meet or explicitly explain each FR/NFR threshold.

### Phase 5 — Report, demonstration, and submission verification (A6 and deliverables)

**Status: Pending**

- [ ] Complete the 10–15 page technical report using the assignment structure, including limitations, conclusion, and future work.
- [ ] Include the corpus/preprocessing record, diagrams, evaluation tables, prompt logs, ontology, guardrail tests, and reproducibility details.
- [ ] Add confirmed contribution statements and an individual lesson from every member.
- [ ] Prepare and rehearse the 8–10 minute group demonstration.
- [ ] Verify the final notebook/code, report references, artifacts, and run instructions from a clean checkout.

**Gate:** every required submission item is present, internally consistent, and demonstrable.

## Completion checklist

- [ ] All Part A rubric rows have evidence and have been reviewed.
- [ ] All required experiments E1–E10 are either completed or clearly reported as not run with a reason and impact.
- [ ] The README and report match the final code, corpus, and measured outputs.
- [ ] No user-owned or source-corpus files were unintentionally changed or removed.

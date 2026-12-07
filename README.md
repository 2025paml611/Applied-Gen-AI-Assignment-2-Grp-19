# RBI Multimodal Document Retrieval

Group project for PCAM ZG516 Applied Generative AI, Assignment 2 Part A. The repository contains a phased ingestion, retrieval, prompting/guardrail, and evaluation prototype for RBI regulatory documents and related presentations.

## Repository structure

```text
.
|-- artifacts/benchmarks/       # Current benchmark outputs and archived runs
|-- data/                       # Corpus, parsed elements, inventory, and golden sets
|-- docs/                       # Plans, reports, retrieval notes, and figures
|-- notebooks/                  # Executable project notebooks
|-- phase1/                     # Corpus generation and ingestion
|-- phase2/                     # Retrieval engine and memory
|-- phase3/                     # Prompt templates, optimization, and guardrails
|-- phase4/                     # Evaluation harness and metrics
|-- scripts/                    # Repository-level scripts
|-- tests/                      # Central test suite and fixtures
|-- requirements.txt
`-- README.md
```

The phase packages remain at the repository root because the notebook and existing imports use their package names. Operational scripts, tests, documentation, and benchmark outputs are grouped in their respective top-level folders.


## Phase 2: Retrieval Engine, Memory and Cache

### Retrieval Architecture

Phase 2 implements the following components:

1. **TF-IDF Index:** In-memory lexical retrieval using unigram and bigram features.
2. **BM25:** Ranking based on term frequency and inverse document frequency.
3. **Weighted Fusion:** Combines normalized TF-IDF and BM25 scores using weights 0.65 and 0.35.
4. **Reciprocal Rank Fusion (RRF):** Combines rankings using reciprocal rank scores.
5. **Conversation Memory:** Maintains recent conversation turns and expands follow-up queries.
6. **LRU Query Cache:** Stores retrieval results in memory and tracks hits, misses and hit rate.

The implementation uses in-memory TF-IDF and BM25 indexes. It does not use an external vector database or dense embedding model.

### Weighted Fusion vs RRF Evaluation

Both methods were evaluated using the same 35 questions from data/golden_set.json.

| Metric | Weighted Fusion | RRF |
|---|---:|---:|
| Recall@1 | 0.4000 | 0.4571 |
| Recall@5 | 0.7429 | 0.7714 |
| Recall@10 | 0.8857 | 0.9143 |
| MRR | 0.5603 | 0.6034 |
| NDCG@10 | 0.6385 | 0.6778 |
| P50 latency (ms) | 131.24 | 161.92 |
| P95 latency (ms) | 194.35 | 237.32 |

RRF achieved better retrieval metrics, while weighted fusion had lower latency. Both methods are retained.

### LRU Query Cache Verification

| Measurement | Result |
|---|---:|
| First search | 101.51 ms |
| Second search | 0.22 ms |
| Cache hits | 1 |
| Cache misses | 1 |
| Cache entries | 1 |
| Hit rate | 50% |
| Retrieved results identical | Yes |

The cache is in-memory and does not persist across application restarts. Latency values represent a single demonstration.

### Phase 2 Testing

The Phase 2 test suite contains 14 passing tests.

| Component | Tests passed |
|---|---:|
| Query Cache | 5 |
| Corpus Store | 3 |
| Hybrid Retriever | 2 |
| Retrieval Engine | 4 |
| Total | 14/14 |

## Setup

Use Python 3.10 or later and run commands from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the project

The parser input is the deduplicated union of `data/corpus/`, `data/raw_corpus/`, and `data/public_rbi_archive/`. It hashes the three roots, parses each unique file content once, preserves source aliases, and keeps golden-set filenames stable when same-named versions differ. For rubric evaluation, only files labeled `archive-mirror` in the inventory are in the proposed public corpus; locally generated documents are supplemental and must be excluded from primary metrics. If `pdfplumber` cannot open a structurally damaged but recoverable PDF, the parser rebuilds it in memory with `pypdf`; original corpus files are not modified.

To rebuild the inventory and parsed elements:

```powershell
python phase1/parse_corpus.py
```

`phase1/parse_corpus.py` rebuilds the inventory and parsed elements from the three existing source roots. Do not run `scripts/build_corpus.py` for the rubric-counted corpus: it generates synthetic supplemental documents.

Run tests:

```powershell
python -m pytest -q tests
```

Run retrieval-only evaluation:

```powershell
python phase2/run_demo.py --source-kind archive-mirror --top-k 10 --output-dir artifacts/benchmarks/current
python phase4/validate_golden_set.py --source-kind archive-mirror --output artifacts/benchmarks/current/phase4_public_golden/golden_validation.json
python phase4/evaluate.py --retrieval-only --source-kind archive-mirror --e3 --e6 --runs 5 --top-k 10 --output-dir artifacts/benchmarks/current/phase4_public_golden_table_intent
```

Run answer generation and evaluation with a locally running Ollama instance:

```powershell
ollama list
ollama pull qwen2.5:3b
python phase4/evaluate_answers.py --model qwen2.5:3b --split both --timeout-seconds 600 --output-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b
```

The first full Qwen3:4b run completed only 8 of 35 cases: 26 stopped at the 1,024-token output limit and one timed out. A final Qwen2.5:3b run subsequently generated all 35 answers, with 11 held out. Its token F1 was 0.5209 full / 0.5813 held out; 29/35 answers passed source/page citation validation. A same-configuration repeat measured 88.6% exact answer agreement and mean paired token F1 of 0.9773. These are lexical/repeatability measures, not semantic correctness. The initial independent faithfulness-judge attempt was incomplete (29/35 judge errors); faithfulness is not yet established. See the [answer-quality audit](docs/reports/phase4_answer_quality_audit.md). The `ollama pull` command downloads the model for local inference; no cloud inference is used. Use `--limit 1` for a smoke run; limited results are explicitly marked `PARTIAL`. The default per-request timeout is 600 seconds and can be adjusted with `--timeout-seconds`. Timed-out cases are recorded as errors and the batch continues. Answer outputs are written separately from the retrieval-only evaluation.

The retrieval and evaluation commands default to `archive-mirror`. The active golden set contains 35 public-source questions (20 text and 15 table) and is validated against the selected corpus, source page, and modality. Use `--source-kind generated` only for supplemental/test runs; those results are not primary rubric evidence. The preserved `data/golden_set_generated.json` is supplemental only.

Outputs are written under `artifacts/benchmarks/current/`. Older benchmark outputs are retained under `artifacts/benchmarks/archive/`. `scripts/run_all.sh` includes the synthetic corpus generator; use it only when intentionally regenerating supplemental test data, not to prepare the rubric-counted corpus.

## Current corpus evidence and limitations

- **Rubric-counted candidate corpus:** 119 RBI PDFs labeled `archive-mirror` in the inventory, stored across `data/corpus/` (69) and `data/public_rbi_archive/` (50). All have distinct SHA-256 hashes verified against the pinned archive's LFS hashes. This exceeds the 100-file minimum mechanically. The source is the [Hugging Face RBI archive](https://huggingface.co/datasets/imsovikde/rbi-regulatory-archive-1991-2026), pinned to revision `5badd34bad7e47408f1745f98e3da44aacec981b` and labeled CC0-1.0. Its dataset card describes untouched RBI PDFs synced from RBI endpoints; it remains a mirror, not a per-document direct RBI URL. Immutable source paths and file URLs are recorded in `data/rbi_public_source_manifest.json`.
- **Supplemental data:** 169 locally generated files (50 PDFs and 119 PPTXs) are retained for controlled tests and excluded from the rubric count unless the instructor approves synthetic documents. The complete parser union has 288 byte-distinct files: 119 public-mirror candidates plus 169 generated files.
- **Successful parse:** all 288 files have `parse_status: parsed`. The public subset contains 4,912 PDF pages and 2,199 extracted tables. The full union contains 4,962 PDF pages, 458 PPTX slides, and 7,788 parsed elements (5,420 text and 2,368 table elements). The parser emits zero image elements.
- The active 35-question golden set uses public-source evidence from 11 distinct PDFs: 20 text and 15 table questions. It currently has no image questions; image extraction and image-based retrieval remain pending.
- The preserved untuned public-corpus baseline measured Recall@10 of 0.857 (35 cases) and 0.909 (11 held-out cases). A table-intent weighting experiment on the unchanged golden set measured 0.943 and 0.909 respectively; full/held-out MRR changed from 0.565/0.523 to 0.610/0.583. Two exact-page misses remain. The final Qwen2.5:3b answer run measured token F1 0.5209 full / 0.5813 held out and passed citation source/page validation for 29/35 cases. The 35-case repeat measured 88.6% exact answer agreement. Faithfulness is not established because the first independent judge run had 29/35 errors and a replacement judge run is pending. Token F1 and repeat agreement are not semantic correctness. See the [final answer results](artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final/answer_results.csv), [answer metrics](artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final/answer_metrics.json), [answer-quality audit](docs/reports/phase4_answer_quality_audit.md), [experiment summary](artifacts/benchmarks/current/phase4_public_golden_table_intent/phase4_summary.md), [baseline results](artifacts/benchmarks/current/phase4_public_golden/phase4_summary.md), and [failure analysis](docs/reports/public_retrieval_failure_analysis.md).
- **Image audit:** a separate `pypdf` file-structure audit found 2,429 embedded image objects in 108 of the 119 public PDFs. These objects have not been extracted, classified as diagrams, or made searchable; the count is not evidence of image-modality retrieval. The earlier 101 repeated flowchart placeholders were removed and are not counted.
- A filename-title normalization audit found 113 distinct title groups across the 119 public PDFs; six titles occur twice. The repeated titles include separately dated/updated editions, draft versus final directions, and differently numbered circulars. Even conservatively counting one file per repeated title leaves 113 groups, above the 100-file threshold; a final publication-identifier review is still needed before claiming 119 distinct publication identities.
- The retrieval store defaults to `archive-mirror`; `--source-kind generated` and `--source-kind all` are explicit alternatives. Phase 2 and Phase 4 reject golden sets with source documents outside the selected corpus, and run metadata records the selected source kind and corpus counts.
- The public golden set is preserved at `data/golden_set.json`; the former generated-only set is kept separately at `data/golden_set_generated.json` for supplemental tests.
- Genuine image extraction/OCR and image-based retrieval remain unimplemented. Do not claim multimodal image retrieval until these are implemented and measured.
- Retrieval uses in-memory TF-IDF/BM25 indexes. It does not currently use a dense embedding model or external vector database.
- Local answer generation is implemented through Ollama in `phase3/ollama_backend.py`; `phase4/evaluate_answers.py` writes to a separate output directory. The final Qwen2.5:3b run generated all 35 answers; token F1 was 0.5209 full / 0.5813 held out, and citation source/page validation passed for 29/35 answers. A repeat run measured 88.6% exact answer agreement. The initial faithfulness judge was incomplete (29/35 errors); see the separate quality audit and do not claim a full faithfulness measurement yet. Token F1 and citation validation are not semantic correctness measures.

See [the Part A implementation plan](docs/IMPLEMENTATION_PLAN.md), [retrieval design notes](docs/retrieval.md), [the Phase 4 technical report](docs/reports/technical_report.md), [the Phase 4 evaluation report](docs/reports/phase4_report.md), [the individual/group reflection](docs/reports/phase4_reflection.md), [corpus authority evidence](docs/reports/corpus_authority.md), [multi-turn evidence](docs/reports/multi_turn_followup.md), and [annotated failure cases](docs/reports/annotated_failure_cases.md) for current details.

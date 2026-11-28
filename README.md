# RBI Multimodal Retrieval System

Group project for **PCAM ZG516 - Applied Generative AI, Assignment 2 (Group 19)**.

This project implements an end-to-end multimodal Retrieval-Augmented Generation (RAG) workflow for Reserve Bank of India regulatory documents, customer FAQs, and ground-truth briefing decks.

## Architecture Diagram

### Interactive Mermaid architecture

```mermaid
graph TD
    A[Raw corpus: 109 documents] --> B[Phase 1: build_corpus.py and parse_corpus.py]
    B --> C[data/parsed_elements.json]
    C --> D[Phase 2: Hybrid TF-IDF and BM25 retrieval]
    D --> E[Phase 3: Guardrails and prompt templates]
    E --> F[Phase 4: Golden-set evaluation]
    F --> G[Benchmark reports and docs/phase4_report.md]

    C --> H[Text chunks]
    C --> I[Markdown tables]
    C --> J[Flowchart and diagram elements]
```

### ASCII architecture flowchart

```text
+----------------------+     +----------------------+     +----------------------+
|  Raw Corpus 109 docs | --> | Phase 1 Ingestion    | --> | Parsed multimodal     |
| 50 PDFs, 50 PPTXs,   |     | build_corpus.py      |     | data/parsed_elements |
| 9 ground-truth decks |     | phase1/parse_corpus.py|     | text, table, image    |
+----------------------+     +----------------------+     +----------+-----------+
                                                                        |
                                                                        v
+----------------------+     +----------------------+     +----------------------+
| Phase 4 Evaluation   | <-- | Phase 3 Guardrails   | <-- | Phase 2 Retrieval    |
| Recall, MRR, E3/E6   |     | prompting, memory    |     | hybrid ranking       |
+----------------------+     +----------------------+     +----------------------+
```

## Quick Start

The complete setup and pipeline can be run with one command:

```powershell
chmod +x run_all.sh
./run_all.sh
```

`run_all.sh` creates a virtual environment, installs dependencies, generates the corpus, runs ingestion, executes the test suite, runs the Phase 4 evaluation harness, and updates the report tables.

## Repository layout

| Path | Purpose |
|---|---|
| `build_corpus.py` | Generates 50 RBI Master Direction PDFs, 50 customer FAQ PPTXs, and 9 golden-set PPTX decks |
| `phase1/parse_corpus.py` | Extracts text, Markdown tables, diagrams/flowcharts, and page/slide coordinates |
| `data/raw_corpus/` | Generated source corpus |
| `data/parsed_elements.json` | Parsed and searchable multimodal elements |
| `data/golden_set.json` | Curated evaluation questions and source locations |
| `data/corpus_inventory.csv`, `data/corpus_inventory.json` | Corpus inventory and document metadata |
| `data/ontology.yaml` | Domain metadata and prompt-routing rules |
| `phase2/` | Hybrid retrieval engine, API, tests, and documentation |
| `phase3/` | Guardrails, prompt templates, self-improvement loop, and benchmark runner |
| `phase4/` | Reproducible evaluation harness and report generator |
| `output/phase4/` | Phase 4 metrics, E3/E6 CSV files, logs, and report assets |
| `docs/phase4_report.md` | Generated Phase 4 group-report evidence |
| `report/` | Architecture diagram and project report resources |

## Setup

Run commands from the repository root using Python 3.10 or later:

```powershell
python -m pip install -r phase2/requirements.txt
python -m pip install pytest
```

## Phase 1: Ingestion (E1)

The verified Phase 1 pipeline is:

1. `build_corpus.py` generates the raw corpus.
2. `phase1/parse_corpus.py` parses PDFs/PPTXs into a normalized JSON element stream.
3. `data/parsed_elements.json` is the ingestion output consumed by retrieval and evaluation.

### Corpus totals

- **109 raw documents**
  - 50 RBI Master Direction PDFs
  - 50 customer FAQ PPTXs
  - 9 golden-set PPTX decks

The parser extracts PDF text/tables and PPTX text/tables/flowchart shapes. Each element carries:

- `element_id`
- `element_type`
- `modality`
- `doc_name`
- `page_or_slide`
- `coordinates`
- `content`

Verified parsed-element coverage in `data/parsed_elements.json` includes:

- 427 text chunks
- 159 Markdown tables
- 100 flowchart/diagram elements
- 686 total parsed elements

Image and diagram records retain shape/slide coordinate metadata and textual descriptions for text-based retrieval.

### Rebuild ingestion

```powershell
python build_corpus.py
python phase1/parse_corpus.py
```

## Run Phase 2 retrieval

Run the retrieval unit tests:

```powershell
python -m pip install pytest
python -m pytest -q phase2/tests/test_retrieval_engine.py
```

Run the retrieval benchmark against the golden set:

```powershell
python phase2/run_demo.py --top-k 10 --output-dir output
```

The engine can also be called from Python:

```python
from phase2.retrieval_engine import RetrievalEngine

engine = RetrievalEngine()
results = engine.search(
    "What is the statutory headline inflation target?",
    top_k=5,
)

for result in results:
    print(result.citation())
    print(result.content)
```

Optional search filters include `modality` (`text`, `table`, or `image`), `doc_name`, and `category`.

## Run Phase 3 experiments

From the repository root:

```powershell
python phase3/run_benchmark.py
```

Phase 3 contains:

- `phase3/guardrails.py` - request-size/rate checks, prompt-injection detection, finance-domain scope checks, PII masking, and citation/grounding output checks.
- `phase3/prompt_templates.py` - zero-shot, f-string, three-shot, ontology/Jinja2, and CREATE-style prompt renderers.
- `phase3/self_improving_loop.py` - a seeded 70/30 development/held-out split and three prompt variants/iterations.
- `phase3/run_benchmark.py` - runs guardrail, prompt-ablation, self-improvement, and consistency demonstrations, then writes a summary report.

## Phase 4: Evaluation

Phase 4 provides a reproducible retrieval-only evaluation harness. The held-out answer-level metrics remain `NOT_RUN` unless an LLM backend is configured.

```powershell
python phase4/evaluate.py --retrieval-only --e3 --e6 --runs 5 --top-k 10 --output-dir output/phase4
python phase4/make_report_tables.py
python -m pytest -q phase4/tests
```

### Verified benchmark metrics

| Split | Cases | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 | P50 latency | P95 latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Full | 35 | 0.3143 | 0.9143 | 0.9143 (91.4%) | 0.5438 | 0.6370 | 1.18 ms | 1.47 ms |
| Held-out | 11 | NOT_AVAILABLE | NOT_AVAILABLE | 0.9091 (90.9%) | 0.5227 | 0.6203 | NOT_AVAILABLE | NOT_AVAILABLE |

Per-modality Recall@10:

| Modality | Recall@10 |
|---|---:|
| Text | 0.9231 |
| Table | 0.9167 |
| Image | 0.9000 |

### E3 and E6 summaries

- **E3:** text-only and full-multimodal retrieval are compared under exact document/page and document/page/modality hit definitions. The reported exact sign test p-value is `1.000`.
- **E6:** 100% top-10 ranking consistency was observed. Guardrail overhead was below `0.03 ms`.
- **Pytest:** `13/13` tests pass with `pytest -q phase4/tests`.
- Answer consistency, answer tokens, and end-to-end latency are `NOT_RUN` until an LLM backend is configured.

Key Phase 4 outputs:

- `output/phase4/retrieval_metrics.json`
- `output/phase4/e3_text_vs_multimodal.csv`
- `output/phase4/e6_nonfunctional.csv`
- `output/phase4/failure_candidates.csv`
- `output/phase4/run_manifest.json`
- `docs/phase4_report.md`

## Current Phase 2 benchmark snapshot

The recorded run in `output/phase2_retrieval_metrics.json` evaluates 35 golden-set questions:

| Metric | Recorded result |
|---|---:|
| Recall@10 | 94.29% |
| MRR | 0.689 |
| P50 retrieval latency | 101.1 ms |
| P95 retrieval latency | 161.168 ms |

These are retrieval-only measurements from one environment and corpus snapshot. They do not measure answer-generation quality or latency. Rerun the benchmark after corpus or ranking changes.

## Limitations

- The retrieval engine builds its TF-IDF and BM25 indexes in memory at startup; it does not persist an index or use a hosted vector database.
- The repository does not include the parser that produced `data/parsed_elements.json`; re-running the downloader alone is not enough to rebuild the complete retrieval corpus.
- Retrieval of image content depends on captions/descriptions already extracted into `data/parsed_elements.json`; Phase 2 does not perform OCR or image understanding.
- Query memory is in-process and short-term. It is not persistent across application restarts.
- Benchmark scores depend on the curated golden set and should be reviewed alongside per-question results in `output/phase2_retrieval_benchmark.csv`.
- This README documents the implemented Part A prototype; it is not a substitute for the assignment report, design diagrams, contribution statement, demonstration, or individual Part B deliverables.

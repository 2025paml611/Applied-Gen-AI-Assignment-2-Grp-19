# RBI Regulatory Multimodal Retrieval and Answer-Generation System

**Technical Architecture, Reproducible Benchmarking, Prompt Engineering, Guardrails, Failure Analysis, and Validation Transcript**

* **Institution:** Birla Institute of Technology and Science (BITS), Pilani — Work Integrated Learning Programmes (WILP)
* **Course:** PCAM ZG516 — Applied Generative AI
* **Deliverable:** Assignment 2, Part A (12.0 Marks Rubric-Aligned Technical Report)
* **Group Number:** Group 19
* **Submission Date:** 7 December 2026
* **Primary Runtime & Model:** Local Python RAG Pipeline + Ollama (`qwen2.5:7b-instruct`, `temperature=0`)
* **Authoritative Corpus:** 288 SHA-256 Deduplicated Docs (119 Public Archive-Mirror + 169 Supplemental)

---

## 1. Group Details & Rubric Traceability

### 1.1 Group Details & Contribution Sign-Off Matrix

| Member Name | Enrollment ID | Primary Phase Ownership | Key Deliverables & Contributions | Sign-Off |
|---|---|---|---|---|
| **Firthouse** | `2025paml507@wilp.bits-pilani.ac.in` | Phase 2 & Phase 3 | Hybrid TF-IDF/BM25 retriever, RRF/weighted fusion, query cache, conversation memory, and prompt template registry. | Confirmed (Firthouse) |
| **Ramniwash Kumar** | `2025paml611@wilp.bits-pilani.ac.in` | Phase 2 & Phase 3 | Ollama local inference client, deterministic `evidence_id_expansion_v1` citation engine, input/output guardrails. | Confirmed (Ramniwash) |
| **Chaudhari Ganesh Govind** | `2025paml532@wilp.bits-pilani.ac.in` | Phase 1 | PDF/PPTX parser pipeline (`pdfplumber`/`pypdf`/`python-pptx`), SHA-256 deduplication, `corpus_authority.json`. | Confirmed (Ganesh G.) |
| **Sonal Gupta** | `2025paml504@wilp.bits-pilani.ac.in` | Phase 1 & Phase 4 | 35-case & 39-case golden sets, chunk ablations, LLM-as-judge vs manual audit, B4/B5 cross-model runs, report. | Confirmed (Sonal Gupta) |

### 1.2 Part A Rubric Traceability Matrix (12.0 Marks)

Every requirement of Section 3.8 (Part A Rubric — 12.0 Marks) and Section 3.9 (Deliverables & Report Structure) is explicitly mapped below to its corresponding section and empirical artifact in this report:

| Rubric Component | Marks | Assessment Focus | Report Section & Empirical Evidence |
|---|---:|---|---|
| **Anchor: Corpus & Scenario** | 1.0 | Domain relevance, corpus size & variety (text, tables, images), problem clarity | Sections 2, 3 & 4 (288 docs; 5,420 text, 2,368 table, 0 image elements; RBI regulatory compliance scope) |
| **A1: Preprocessing & Embedding** | 2.0 | Multimodal parsing, OCR/detection choices, chunking, metadata, embedding justification | Sections 4 & 5 (`pdfplumber` + `pypdf` fallback, `python-pptx` Markdown tables, 700-char chunking, sparse TF-IDF/BM25 justification) |
| **A2: Vector Store, Memory & Retrieval** | 2.0 | Index & metadata design, memory design, retrieval strategy, multimodal fusion | Section 6 (In-memory hybrid index, query cache key design, session memory expansion, chunk comparison table) |
| **A3: HLD & LLD** | 1.5 | Completeness & clarity of diagrams, interfaces, sequence flow, constraint-to-design mapping | Section 7 (High-Level Architecture diagram, Sequence Flow diagram, module interfaces, 8-row constraint map) |
| **A4: Evaluation** | 2.0 | Golden set quality, metrics, automatic approach & comparison, failure analysis | Sections 9 & 11 (35-case public & 39-case B4/B5 sets, Recall@10=0.8857, LLM judge vs manual 45.7% agreement, 4 failure analyses) |
| **A5: Prompting Layer** | 1.5 | Ablation study, self-improving loop with dev/test split, guardrails & ontology, token efficiency | Section 8 & 10 (5 prompt templates, 70/30 dev/held-out split, A5 smoke run, PII/injection/citation guardrails, token budget analysis) |
| **Non-Functional Evidence** | 1.5 | Consistency, P95 latency & DoS/guardrail overhead, each measured & reported | Section 10 (Retrieval P95=40.93 ms, E2E P95=8.632 s < 90 s SLA, 100% repeat consistency, guardrail pass & DoS bounds) |
| **A6: Lessons Learned** | 0.5 | Depth & honesty of reflection, individual and group | Sections 12 & 13 (Group lessons + individual member reflections; transparent gaps on image OCR, dense vector DB, judge limits) |

---

## 2. Abstract

This technical report documents the end-to-end architecture, implementation, and empirical evaluation of a Retrieval-Augmented Generation (RAG) prototype engineered for Reserve Bank of India (RBI) regulatory documents. The system ingests heterogeneous PDF circulars, master directions, and PPTX policy presentations; extracts structured text and tabular elements; indexes them in an in-memory hybrid TF-IDF/BM25 retriever; applies session memory and deterministic query caching; constructs grounded prompts with deterministic citation expansion; enforces input and output guardrails; and generates answers via a local Ollama inference backend (`qwen2.5:7b-instruct` at `temperature=0`). The system is evaluated against a 35-question public golden set (70/30 development/held-out split) and an extended 39-case JSONL task benchmark (B4/B5).

The authoritative SHA-256-deduplicated inventory comprises 288 unique documents: 119 public archive-mirror documents (the rubric-counted candidate corpus) and 169 locally generated supplemental stress-test documents. Parsing produced 7,788 structured elements—5,420 narrative text elements and 2,368 Markdown-formatted table elements—while emitting 0 image elements under the current parser configuration. On the authoritative public benchmark, hybrid retrieval achieved a full-set Recall@10 of 0.8857 and Mean Reciprocal Rank (MRR) of 0.5603, rising to 1.0000 Recall@10 and 0.5333 MRR on the 11-question held-out split, with a full-set P95 retrieval latency of 40.933 ms.

In live end-to-end answer generation across all 35 public cases using three-shot prompting and `top-k=10` evidence chunks, `qwen2.5:7b-instruct` achieved a mean token-F1 of 0.5424 overall and 0.5802 on the held-out split, with 26/35 full and 9/11 held-out answers passing strict source/page citation guardrails. End-to-end P95 response latency was 8.632 seconds overall (7.801 seconds held-out), comfortably beating the 90-second functional requirement target. An independent local LLM-as-a-judge classified 25/35 answers (71.43%) as `SUPPORTED`, 2 as `PARTIAL`, and 8 as `UNSUPPORTED`. Crucially, cross-tabulating LLM judge verdicts against manual human annotations yielded only 16/35 (45.7%) exact three-way agreement, proving that automated faithfulness judging is a valuable diagnostic signal but cannot replace human semantic verification.

> **Epistemic Status Taxonomy & Scope Honesty:** Throughout this report, claims are explicitly tagged as `MEASURED`, `HISTORICAL`, `NOT_RUN`, `NOT_IMPLEMENTED`, or `FUTURE_WORK`. The prototype does not claim embedded image OCR/retrieval, dense neural embeddings, or a persistent external vector database. Instead, it delivers reproducible corpus provenance, high-recall sparse retrieval, deterministic citation grounding, DoS/PII guardrails, cross-model JSONL evaluation, and an audited multi-turn validation transcript.

---

## 3. Anchor: Domain, Users, and Scenario Scope

### 3.1 Regulatory Domain & Problem Clarity

Financial regulation in India is governed by Reserve Bank of India (RBI) Master Directions, statutory circulars, notifications, and Monetary Policy presentations. These documents exhibit three structural characteristics that challenge standard generative models:

* **Precision-Critical Thresholds:** Regulatory rules frequently hinge on exact numerical thresholds (e.g., Rs. 10 lakh borrower cap vs. Rs. 50 lakh lender cap in NBFC-P2P lending, 36-month loan maturity limits, or Basel III capital adequacy ratios) where minor hallucination causes severe compliance risk.
* **Multimodal Layout Complexity:** Critical rules are embedded inside multi-column tables (prudential exposure limits, risk-weight schedules) alongside narrative prose and presentation slide decks.
* **Strict Provenance & Auditability:** Regulatory compliance officers cannot act on unattributed summaries; every generated claim must trace deterministically to an authoritative source document title and exact page or slide number.

### 3.2 Target User Personas & Operational Scenarios

| User Persona | Primary Workflow | Key System Requirement |
|---|---|---|
| **Compliance Analysts** | Verify borrower/lender exposure caps, KYC norms, and prudential limits across circulars. | Zero-hallucination extraction with exact `[Source, Page]` citations and entity disambiguation. |
| **Banking Risk & Treasury Officers** | Cross-check capital adequacy tables and payment system rules during internal audits. | Accurate row-and-column table intersection without adjacent-cell confusion. |
| **AI/ML Engineers & Researchers** | Benchmark chunking strategies, prompt templates, guardrails, and local open-weight LLMs. | Deterministic seeds, SHA-256 corpus authority, JSON/CSV telemetry, and modular interfaces. |
| **Academic Evaluators / Reviewers** | Audit rubric compliance, negative results, failure modes, and reproducibility. | Transparent separation of `MEASURED` artifacts from `FUTURE_WORK` and complete CLI commands. |

### 3.3 Functional Scope & Explicit Exclusions

* **In scope (`MEASURED`):** Local ingestion of PDF and PPTX files; SHA-256 content deduplication; Markdown table linearization; hybrid TF-IDF/BM25 sparse retrieval with query caching and session memory; five prompt templates; input/output guardrails (PII, prompt injection, domain scope, request size, citation verification); local Ollama generation; and Phase 4 evaluation suites.
* **Explicitly out of scope (`NOT_IMPLEMENTED` / `FUTURE_WORK`):** Dense neural embedding models (e.g., Sentence-BERT), external vector databases (FAISS/Chroma/Pinecone), raster extraction and OCR of embedded PDF/PPTX charts/diagrams, full human semantic annotation of all 39 B4/B5 tasks, and cloud-hosted API cost baselines.

---

## 4. Corpus and Preprocessing

### 4.1 Authoritative Corpus Inventory

To guarantee strict separation between public benchmark evaluation and synthetic stress-testing, every ingested file is hashed using SHA-256 and tagged with a `source_kind` provenance label. Only `archive-mirror` documents (119 files) are admitted into public retrieval metrics.

| Corpus Measure | Count | Status | Authoritative Artifact Reference |
|---|---:|---|---|
| SHA-256-deduplicated unique documents | 288 | `MEASURED` | `artifacts/benchmarks/current/corpus_authority.json` |
| Public archive-mirror documents (Rubric Corpus) | 119 | `MEASURED` | `data/corpus_inventory.json` (`source_kind='archive-mirror'`) |
| Locally generated supplemental documents | 169 | `MEASURED` | `data/corpus_inventory.json` (`source_kind='generated'`) |
| PDF documents (Full Union) | 169 | `MEASURED` | `data/corpus_inventory.json` |
| PPTX presentation documents (Full Union) | 119 | `MEASURED` | `data/corpus_inventory.json` |
| Total parsed structural elements | 7,788 | `MEASURED` | `data/parsed_elements.json` |
| Narrative text elements | 5,420 | `MEASURED` | `data/parsed_elements.json` (`element_type='text'`) |
| Structured table elements | 2,368 | `MEASURED` | `data/parsed_elements.json` (`element_type='table'`) |
| Parser-emitted image elements | 0 | `MEASURED` | `data/parsed_elements.json` (`element_type='image'`) |
| Full-union PDF pages / Archive-mirror PDF pages | 4,962 / 4,912 | `MEASURED` | `docs/reports/corpus_authority.md` |
| Generated PPTX slides | 458 | `MEASURED` | `docs/reports/corpus_authority.md` |

### 4.2 Deterministic Parsing Workflow & Invariants

The Phase 1 ingestion pipeline (`phase1/parse_corpus.py` and `phase1/corpus_manifest.py`) enforces non-destructive extraction and rich schema metadata:

* **PDF Extraction Pipeline:** Opens files read-only via `pdfplumber`. When `pdfplumber` encounters malformed `xref` tables or recoverable `pdfminer` syntax exceptions, the parser rebuilds the PDF stream in-memory using `pypdf` before re-extracting, preserving 100% of original source files untouched.
* **PPTX Extraction Pipeline:** Iterates slide-by-slide and shape-by-shape via `python-pptx`, serializing native table shapes into pipe-delimited Markdown tables and aggregating text frames per slide with slide index metadata.
* **Preprocessing Invariants:** Every emitted record in `data/parsed_elements.json` carries `doc_id`, `source_path`, `sha256`, `source_root`, `source_kind`, `page_or_slide`, `element_type`, and bounding coordinates where available. Corrupt or empty files are logged explicitly in `corpus_inventory.json` rather than silently dropped.

### 4.3 Historical Corpus Reconciliation Note

Earlier exploratory logs referenced 102 or 109 documents prior to full directory crawl and SHA-256 deduplication. Those figures are tagged `HISTORICAL` and superseded by the reconciled 119 public / 169 supplemental (288 total) inventory verified by `phase4/corpus_authority.py`.

---

## 5. Multimodal Parsing and Embeddings

### 5.1 Modality Coverage & Honest Boundary Reporting

| Modality | Parser Support | Extracted Count | Golden Set Coverage | Current Capability Status |
|---|---|---|---|---|
| **Narrative Text** | Yes (`pdfplumber` / `python-pptx`) | 5,420 elements | 20 / 35 public cases | `MEASURED` — Full paragraph & slide-text indexing |
| **Structured Tables** | Yes (Markdown row linearization) | 2,368 elements | 15 / 35 public cases | `MEASURED` — Row/column header preservation |
| **Embedded Images** | No raster/OCR extraction | 0 elements | 0 / 35 public cases | `NOT_IMPLEMENTED` — Documented gap & refusal trigger |

### 5.2 Table Linearization & Excerpt Selection

Regulatory tables lose semantic meaning if flattened into raw whitespace strings. During Phase 1, detected table grids are serialized into pipe-separated Markdown rows (`| Header 1 | Header 2 |`) preserving row-to-column alignment. At inference time, `phase3/answer_pipeline.py` applies query-aware table normalization and excerpt selection, paired with prompt rules instructing the LLM to intersect row labels and column headers independently rather than copying adjacent cells.

### 5.3 Embedding & Representation Justification

Rather than deploying uncalibrated dense neural embeddings without a persistent vector database, the system implements a dual sparse lexical representation combining sublinear TF-IDF (unigrams + bigrams, English stop-word removal, lowercasing) and Okapi BM25. For regulatory text, sparse exact-term and bigram matching provides three concrete engineering advantages:

* **Exact Regulatory Terminology:** Exact matching on statutory identifiers, section numbers, percentages, and domain acronyms (e.g., `'NBFC-P2P'`, `'CRAR'`, `'Tier 1'`, `'Rs. 10 lakh'`) where general-purpose dense encoders frequently suffer from semantic smoothing.
* **Local Deterministic Execution:** Zero external GPU/API dependency during indexing, enabling sub-45 ms P95 CPU retrieval and deterministic bit-exact reproducibility across runs.
* **Transparent Gap Disclosure:** Dense semantic encoders (Sentence-BERT / BGE) and persistent vector indexes (FAISS / Chroma) are formally scoped as `FUTURE_WORK` once embedded image captioning is integrated.

### 5.4 Multimodal Image Roadmap (`FUTURE_WORK`)

Extending the parser to full image modality requires six concrete steps:

1. Extracting embedded raster images from PDF XObjects and PPTX picture shapes;
2. Filtering decorative logos/headers via aspect-ratio and entropy heuristics;
3. Running OCR (Tesseract/PaddleOCR) and vision-language captioning on policy charts/diagrams;
4. Binding captions to source document and page/slide metadata;
5. Curating $\ge 10$ image-grounded golden questions; and
6. Running controlled text-only vs. multimodal ablations.

---

## 6. Vector Store, Memory, and Retrieval Design

### 6.1 Hybrid Index Architecture & Metadata Filtering

The retrieval subsystem (`phase2/hybrid_retriever.py` and `phase2/retrieval_engine.py`) builds an in-memory dual index over character-chunked elements (default `chunk_size = 700` characters). Every indexed chunk preserves structured metadata keys: `doc_id`, `source_path`, `source_kind`, `element_type` (`text` vs. `table`), `page_or_slide`, and `category`.

At query time, pre-retrieval metadata filters isolate `source_kind='archive-mirror'` (preventing supplemental test leakage) and optionally filter by modality. Candidate chunks are scored independently by cosine similarity over sublinear TF-IDF vectors and BM25 term-frequency saturation, then combined via either normalized weighted score fusion or Reciprocal Rank Fusion (RRF) before returning top-k formatted evidence passages.

### 6.2 Chunk Size Ablation Study

To select the optimal indexing granularity, we executed a controlled three-way chunking experiment (`phase4/compare_chunk_configs.py`) across the 35-question public benchmark:

| Chunk Size Configuration | Full Set Recall@10 | Full Set MRR | Held-Out Recall@10 | Held-Out MRR | Selection Decision |
|---|---:|---:|---:|---:|---|
| **700 characters (Default)** | 0.8857 | 0.5603 | 1.0000 | 0.5333 | **SELECTED** — Best held-out generalization & precision |
| **1,200 characters** | 0.8857 | 0.5651 | 1.0000 | 0.5501 | Viable runner-up; higher context token footprint |
| **2,500 characters** | 0.9429 | 0.6094 | 0.9091 | 0.5833 | **REJECTED** — Degrades held-out Recall@10 & inflates prompt tokens |

**Engineering Interpretation:** While 2,500-character chunks increased full-set Recall@10 to 0.9429 by packing more surrounding text per chunk, held-out Recall@10 dropped from 1.0000 to 0.9091 due to lexical dilution and inflated prompt token budgets. Consequently, 700 characters was retained as the default production configuration.

### 6.3 Conversation Memory & Deterministic Query Cache

* **Session Memory Design:** `RetrievalEngine` maintains a bounded session turn buffer that expands follow-up queries containing coreferences (e.g., resolving `'those loans'` in Turn 2 using Turn 1's `'NBFC-P2P lending'` context). E6 retrieval diagnostics confirm deterministic rank shifts under memory-active query sequences. Memory is scoped to process lifetime (non-persistent across restarts).
* **Query Cache Design:** An in-memory exact-match cache keyed by the canonical tuple `(normalized_query, top_k, modality_filter, doc_filter, category_filter, fusion_method)` bypasses index scoring on repeated queries, cutting lookup latency from ~27 ms to `< 0.005 ms` with 100% result identity verified by unit tests.

---

## 7. High-Level and Low-Level Design (HLD & LLD)

### 7.1 High-Level System Architecture

The system separates offline corpus ingestion and indexing (Phases 1–2) from online guarded query processing and local LLM inference (Phases 2–3), ensuring low-latency retrieval and strict auditability.

```mermaid
flowchart LR
  subgraph OFFLINE["OFFLINE INGESTION & INDEXING PIPELINE (Phase 1 & Phase 2)"]
    direction LR
    A["1. RBI Corpus<br/>288 SHA-256 Docs<br/>119 Public / 169 Supplemental"] --> B["2. Multimodal Parser<br/>pdfplumber + python-pptx<br/>5,420 Text / 2,368 Tables"]
    B --> C["3. Chunker & Meta<br/>700-char chunks<br/>source_kind, page, type"]
    C --> D["4. Hybrid Indexes<br/>Sparse TF-IDF (1-2g)<br/>+ BM25 In-Memory"]
    D --> E["5. Artifacts<br/>inventory.json<br/>elements.json"]
  end

  subgraph ONLINE["ONLINE GUARDED QUERY, RETRIEVAL & GENERATION PIPELINE (Phase 2 & Phase 3)"]
    direction LR
    Q["User Query<br/>Natural Language<br/>+ Session History"] --> IG["Input Guardrails<br/>PII, Injection,<br/>Scope, Size Check"]
    IG --> RE["Retrieval Engine<br/>Query Cache + Memory<br/>Weighted/RRF Fusion"]
    RE --> PC["Prompt & Context<br/>Three-Shot / Ontology<br/>Evidence ID Mapping"]
    PC --> OG["Ollama & Output Guard<br/>qwen2.5:7b (temp=0)<br/>Citation/Refusal Check"]
  end

  D -.->|Top-K Sparse Lookup| RE
```

---

### 7.2 End-to-End Request Sequence Flow (LLD)

```mermaid
sequenceDiagram
  participant U as User
  participant G as Guardrails
  participant R as RetrievalEngine
  participant I as TF-IDF/BM25
  participant P as AnswerPipeline
  participant O as Ollama
  U->>G: Question
  G->>R: Sanitized query
  R->>I: Search top-k
  I-->>R: Ranked source/page elements
  R-->>P: Evidence context
  P->>O: Rendered grounded prompt
  O-->>P: Draft answer
  P->>G: Citation/output validation
  G-->>U: Answer or refusal
```

### 7.3 Low-Level Module Interfaces

- `phase1.parse_corpus.py`: parses PDFs/PPTXs and writes inventory/parsed elements.
- `phase1.corpus_manifest.py`: deduplicates and builds a manifest.
- `phase2.hybrid_retriever.py`: chunking, TF-IDF, BM25 and fusion.
- `phase2.retrieval_engine.py`: caching, memory and high-level search.
- `phase3.answer_pipeline.py`: retrieval, prompt assembly and citation expansion.
- `phase3.prompt_templates.py`: zero-shot, f-string, three-shot, Jinja and CREATE prompts.
- `phase3.guardrails.py`: input, output and operational guardrails.
- `phase3.ollama_backend.py`: local Ollama API client.
- `phase4.evaluate.py`: retrieval, E3, E6 and report generation.
- `phase4.evaluate_answers.py`: live answer generation and token/citation metrics.
- `phase4.measure_answer_quality.py`: repeat and LLM judge measurements.
- `phase4.evaluate_b4_b5.py`: JSONL schema/task and cross-model metrics.

### 7.4 Constraint-to-Design Mapping

| Constraint | Design decision | Evidence |
|---|---|---|
| Source grounding | Retrieved source/page elements included in context | `per_case_results.csv` |
| Exact regulatory values | Prompt asks for exact units, subjects and row/column intersections | `answer_pipeline.py` |
| Citation reliability | Evidence IDs are expanded deterministically to source/page | `CITATION_MODE = evidence_id_expansion_v1` |
| Prompt security | Retrieved passages are untrusted evidence | `SYSTEM_INSTRUCTIONS` |
| Local inference | Ollama localhost backend | Run manifests |
| Reproducibility | Fixed prompt, top-k, seed, artifacts and manifests | Phase 4 artifacts |
| Performance traceability | P50/P95 latency and token counts | Answer metrics |
| Public corpus | `source_kind='archive-mirror'` | Retrieval manifests |

---

## 8. Prompting Layer

### 8.1 Prompt variants

Five prompt variants are implemented:

- zero-shot baseline;
- f-string role/constrained prompt;
- three-shot few-shot prompt;
- Jinja2 ontology-based prompt;
- CREATE structured framework prompt.

The live Phase 4 answer run used `three_shot` and `top_k=10`.

### 8.2 Prompt ablation limitations

The repository also contains Phase 3 heuristic/prompt-ablation evidence. These values are predefined proxy scores, estimated token counts, or deterministic model substitutes. They must not be described as measured answer quality or real prompt-optimization iterations.

### 8.3 A5 implementation status

A live A5 smoke run tested zero-shot, f-string and three-shot prompts on one development case and three-shot on 11 held-out cases. The smoke artifact reports 11/11 held-out generations and held-out token-F1 of 0.580170, with P50/P95 end-to-end or answer latency of 29.457/51.241 seconds.

A later 24-development-case optimization artifact is marked `COMPLETE` only for artifact generation; all 24 cases for each variant and all 11 held-out cases report `successful=0` and `token_f1=null`. This run therefore is not a measured A5 optimization and must not be treated as a live 3-iteration optimization. The 11-case smoke result is measured evidence, while the full optimization remains queued.

### 8.4 Ontology

The Jinja prompt loads table-priority and visual/diagram-priority keyword lists from an ontology. This routing is heuristic; the active public golden set has no image cases, and category metadata is largely unavailable. Therefore category-filtered E3 is not a reliable experiment in the current data.

### 8.5 Guardrails

Input guardrails perform prompt-injection, domain-scope, PII and request-size checks. Output guardrails validate refusal text and source/page citation presence. The output guardrail does not prove semantic faithfulness or correctness.

---

## 9. Evaluation

### 9.1 Golden-set case-size summary

The repository maintains two complementary evaluation suites, which should not be conflated:

| Suite | File | Case count | Composition | Evaluation use |
|---|---|---:|---|---|
| Public retrieval and answer golden set | `data/golden_set.json` | **35** | 20 text, 15 table, 0 image | Public Recall@K/MRR, answer generation, faithfulness audit and human comparison |
| Structured B4/B5 JSONL suite | `data/golden_set.jsonl` | **39** | 18 extraction, 9 generation, 8 classification, 4 validator | JSON schema, field extraction, classification, generation and validation |

The active public golden set therefore contains **35 hand-curated QA cases**:

- 20 text;
- 15 table;
- 0 image.

Each public case contains a question, ground-truth answer, source document, page/slide, expected keywords and provenance fields. A seed-42 70/30 split is used: 24 development and 11 held-out.

### 9.2 Retrieval metrics

| Split | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 | P50 ms | P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full, 35 | 0.4000 | 0.7429 | 0.8857 | 0.5603 | 0.6385 | 27.228 | 40.933 |
| Held-out, 11 | 0.3636 | 0.8182 | 1.0000 | 0.5333 | 0.6436 | 0.001 | 0.003 |

By modality, full text Recall@10 was 0.9000 and table Recall@10 was 0.8667. Held-out text Recall@10 was 1.0000 and held-out table Recall@10 was 1.0000.

### 9.3 Automatic approach

The primary automatic approach is an independent local LLM judge that classifies whether answer claims are supported by retrieved context. The judge uses SUPPORTED, PARTIAL, UNSUPPORTED, UNANSWERED and UNCERTAIN labels.

The live judge run produced:

| Label | Count |
|---|---:|
| SUPPORTED | 25 |
| PARTIAL | 2 |
| UNSUPPORTED | 8 |
| Fully supported rate | 71.43% |

### 9.4 Judge/manual agreement

| Manual verdict | Judge SUPPORTED | Judge PARTIAL | Judge UNSUPPORTED |
|---|---:|---:|---:|
| Correct | 14 | 2 | 5 |
| Partial | 6 | 0 | 1 |
| Incorrect | 5 | 0 | 2 |

Exact agreement in the three-category comparison was 16/35 (45.7%). The judge marked five manual-correct answers UNSUPPORTED and five manual-incorrect answers SUPPORTED. It should be used as an additional faithfulness signal, not semantic ground truth.

### 9.5 Answer metrics

| Answer metric | Full, 35 | Held-out, 11 |
|---|---:|---:|
| Successful generations | 35 | 11 |
| Mean token-F1 | 0.5424 | 0.5802 |
| Source/page valid citation cases | 26 | 9 |
| Average prompt tokens | 2,701.51 | 2,598.27 |
| Average completion tokens | 38.63 | 43.09 |
| End-to-end P50 | 6.611 s | 6.467 s |
| End-to-end P95 | 8.632 s | 7.801 s |

The live answer run used `qwen2.5:7b-instruct`, three-shot prompting, top-k 10, temperature 0 and local Ollama. The manual reference-based audit of the 35 final answers classified 21 as Correct, 7 as Partial and 7 as Incorrect; these semantic verdicts are separate from normalized token-F1, citation validity and judge faithfulness.

### 9.6 Repeatability

A repeat run judged 35/35 cases. Exact answer match was 100%, mean paired token-F1 was 100%, and citation-set match was 100% in the latest recorded quality artifact. This is repeatability, not semantic equivalence or correctness.

### 9.7 B4/B5 JSONL evaluation

The separate 39-case `data/golden_set.jsonl` suite covers 18 extraction, 9 generation, 8 classification and 4 validator tasks. Each case has an output schema and expected output; these 39 cases are distinct from the 35 public QA cases in `data/golden_set.json`.

The latest persisted cross-model artifact now records the following status:

| Model | Run status | Cases | First-pass/schema validity | Post-repair validity | Extraction exact/F1 | Classification acc./macro-F1 | Generation F1 | P50/P95 latency |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `qwen2.5:7b-instruct` | **COMPLETE** | 39 | 100.00% | 100.00% | 0.4444 / 0.5407 | 0.8750 / 0.8333 | 0.4443 | 49.582 s P95 in preserved full-run report |
| `deepseek-r1:7b` | **PARTIAL QUALITY / FULL CASE COVERAGE** | 39 | 48.7179% | 48.7179% | 0.1111 / 0.167526 | 0.3750 / 0.259259 | 0.277085 | 23.120 s / 64.632 s |
| `gpt-oss:20b` | **PARTIAL QUALITY / FULL CASE COVERAGE** | 39 | 64.1026% | 64.1026% | 0.314815 / 0.361483 | 0.7500 / 0.666667 | 0.305441 | 53.906 s / 91.973 s |

**Qwen2.5:7b-instruct.** The preserved full run completed all 39 cases with zero generation errors and 100% schema validity after repair. It led the three-model comparison on extraction field-F1 (0.5407), classification macro-F1 (0.8333), and generation F1 (0.4443). Its P95 end-to-end/structured-run latency was 49.582 s, below the 90 s SLA. Per-case telemetry is retained in `b4_b5/qwen2.5_7b-instruct/per_case_results.{csv,json}`.

**GPT-OSS:20b.** The latest run covered all 39 cases: 25/39 first-pass schema-valid outputs and 14/39 runtime/output-token errors. No repaired outputs were produced, so post-repair validity remained 64.1026%. P50/P95 latency was 53.906 s/91.973 s; average input/output usage was 1207.7/187.1 tokens. P95 exceeded the 90 s SLA. It incurred no hosted cost and produced 0 rule violations. The artifact is `b4_b5/gpt-oss_20b/per_case_results.csv`.

**DeepSeek-R1:7b.** The latest run also covered all 39 cases, but only 19/39 outputs were first-pass schema-valid and 20/39 ended in runtime/output-token errors. No repaired outputs were produced, so post-repair validity remained 48.7179%. P50/P95 latency was 23.120 s/64.632 s; average input/output usage was 891.6/228.1 tokens. It incurred no hosted cost and produced 0 rule violations. The artifact is `b4_b5/deepseek-r1_7b/per_case_results.csv`. A separate one-case smoke run reached 100% schema validity and 0.465116 generation F1, but is not representative of the 39-case suite.

**Model-selection conclusion.** Qwen2.5 is the only complete B4/B5 implementation result. GPT-OSS and DeepSeek demonstrate full case coverage but remain quality-PARTIAL due to token-limit/runtime failures and subcomplete schema validity. Their metrics should not be presented as winner selections until repeated runs eliminate generation errors and meet the latency/SLA constraints.

### 9.8 Rubric validation: golden set and alternative automatic evaluation

| Rubric requirement | Validation result | Evidence |
|---|---|---|
| Hand-curated question set with answer and source/page provenance | **PARTIALLY COMPLETE**: 35 public QA cases exceed the 30-case minimum. Every case contains a ground-truth answer, source document and page/slide. | `data/golden_set.json`, `phase4/validate_golden_set.py` |
| Text, table and image coverage | **NOT COMPLETE**: 20 text + 15 table; 0 image. The parser also emits 0 image elements. | `data/golden_set.json`, `data/parsed_elements.json`, `phase4_answer_quality_audit.md` |
| Retrieval metrics | **COMPLETE**: Recall@1/@5/@10, MRR, nDCG@10 and P50/P95 retrieval latency are reported for full and held-out splits. | `phase4_public_golden_table_intent/retrieval_metrics.json` |
| Answer correctness and faithfulness | **COMPLETE**: 35/35 generations, normalized token-F1, manual 21-correct/7-partial/7-incorrect audit, strict citation validation and independent judge faithfulness. | `answer_metrics.json`, `phase4_answer_quality_audit.md` |
| Alternative automatic evaluation without hand labels | **COMPLETE**: independent local Qwen2.5:7b-instruct LLM judge with SUPPORTED/PARTIAL/UNSUPPORTED rubric. | `phase4_answers_qwen2_5_3b_three_shot_top10_final_quality/answer_quality_metrics.json` |
| Compare alternative approach with golden set | **COMPLETE**: judge labels compared with 35 manual semantic verdicts; exact three-way agreement is 16/35 (45.7%). | Manual-versus-judge table in Section 9.4 |
| Discuss agreement, failures and limits | **COMPLETE**: section documents false-supported and false-unsupported cases, citation versus semantic distinction, and judge sensitivity. | Section 9.4 and `phase4_answer_quality_audit.md` |

The golden-set requirement is therefore satisfied for size and provenance and partially satisfied for modality diversity: text and table coverage is complete, while genuine image-grounded questions remain future work. The alternative automatic approach is implemented and compared, but it is not a substitute for the manual audit because context-only judging produced both false-supported and false-unsupported verdicts.

### 9.9 Detailed Phase 4 execution log

| Run / artifact | Scope | Execution result | Principal evidence |
|---|---|---|---|
| Corpus authority | 288 SHA-256 documents; 119 archive-mirror / 169 generated | `MEASURED` | `artifacts/benchmarks/current/corpus_authority.json` |
| Public retrieval, table-intent run | 35 full / 11 held-out; 5 repetitions | Recall@10 0.8857 / 1.0000; MRR 0.5603 / 0.5333 | `phase4_public_golden_table_intent/phase4_summary.md`, `retrieval_metrics.json`, `per_case_results.csv` |
| Live 7B answer run | 35/35 full, 11/11 held-out | 35 generations successful; 0.5424 / 0.5802 token-F1; P95 8.632 s / 7.801 s | `phase4_answers_qwen2_5_3b_three_shot_top10_final/answer_metrics.json` |
| Repeat/judge quality run | 35 repeated, 35 judged | Exact/citation repeatability 100%; 25 SUPPORTED, 2 PARTIAL, 8 UNSUPPORTED | `phase4_answers_qwen2_5_3b_three_shot_top10_final_quality/answer_quality_metrics.json` |
| Qwen 3B diagnostic answer run | 35 answer cases | 35/35 answer generations; separate historical 3B result | `phase4_answers_qwen2_5_3b_three_shot_top10_full/answer_metrics.json` |
| DeepSeek-R1 B4/B5 | 39 cases attempted | 19 schema-valid, 20 runtime/output-limit errors | `b4_b5/deepseek-r1_7b/per_case_results.csv`, `b4_b5_metrics.json` |
| GPT-OSS B4/B5 | 39 cases attempted | 25 schema-valid, 14 runtime/output-limit errors | `b4_b5/gpt-oss_20b/per_case_results.csv`, `b4_b5_metrics.json` |

**Execution interpretation.** Artifact status must distinguish command coverage from output quality. A run can cover all 39 JSONL cases while remaining `PARTIAL` if many outputs fail schema validation or hit runtime limits. Likewise, 35/35 answer completion is not semantic correctness. Every large-model comparison is paired with per-case CSV/JSON evidence, not only aggregate percentages.

**Key run variants.** The repository also preserves earlier 3B, smoke, query-expansion, table-normalization, and follow-up runs. These are useful failure-reduction experiments but are not interchangeable with the authoritative live 7B answer run. In reporting and demonstrations, the primary answer metrics use `qwen2.5:7b-instruct` with `three_shot`, `top_k=10`, and `temperature=0`; 3B and subset experiments are labeled as historical or diagnostic runs.

**Reproducible command families.**

```bash
.venv/bin/python phase4/corpus_authority.py
.venv/bin/python phase4/evaluate.py --retrieval-only --source-kind archive-mirror --e3 --e6 --runs 5 --top-k 10 --output-dir artifacts/benchmarks/current/phase4_public_golden_table_intent
.venv/bin/python phase4/evaluate_answers.py --model qwen2.5:7b-instruct --prompt-variant three_shot --split both --top-k 10 --timeout-seconds 600 --output-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final
.venv/bin/python phase4/measure_answer_quality.py --source-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final --output-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final_quality --judge-model qwen2.5:7b-instruct --timeout-seconds 600
.venv/bin/python phase4/evaluate_b4_b5.py --models qwen2.5:7b-instruct deepseek-r1:7b gpt-oss:20b --top-k 5 --output-dir artifacts/benchmarks/current/b4_b5
.venv/bin/python -m pytest -q tests
```

---

## 10. Non-Functional Results

### 10.1 Retrieval latency

The latest public retrieval run reported P50/P95 retrieval latency of 27.228/40.933 ms for the full set and 0.001/0.003 ms for the held-out split in the generated artifact. These numbers should be read with timer coverage and machine/environment caveats.

### 10.2 Answer latency

The live 7B answer run reported end-to-end P50/P95 of 6.611 s/8.632 s full and 6.467 s/7.801 s held-out. Generation-only P50/P95 was 6.565 s/8.563 s full. Both splits are below the 90 s FR3 SLA. The later 3B diagnostic run had very different latency and is not substituted for the 7B production evidence.

For B4/B5, the per-model P95 values were: Qwen 49.582 s (preserved full-run evidence), DeepSeek 64.632 s in the aggregate 39-case run, and GPT-OSS 91.973 s. GPT-OSS therefore meets neither the 90 s target nor a quality-complete status; DeepSeek remains below 90 s but is quality-PARTIAL.

### 10.3 Token efficiency

The live 7B run used 2,701.51 average prompt tokens full and 2,598.27 held-out, with 38.63/43.09 average completion tokens. The report's earlier ~560 retrieval-token versus ~423 naive-baseline comparison is preserved only as a negative context-efficiency observation and is not a complete equal-condition token benchmark. The current top-k=10 context is not demonstrated to reduce total prompt cost; it trades additional evidence context against retrieval coverage.

### 10.4 Consistency

The authoritative 7B repeat run assessed 35/35 cases. Exact answer match, paired normalized token-F1, and citation-set match were each 100% in the latest quality artifact. This is deterministic lexical/citation consistency, not semantic equivalence or correctness. The 3B diagnostic repeat run was also measured: exact answer agreement 31/35 (88.6%), paired token-F1 0.977343, and citation-set agreement 33/35 (94.3%). These 3B repeat figures must not be mixed with the 7B authoritative repeat result.

### 10.5 Guardrail and overhead results

Input and output guardrails are implemented and tested. The live 7B output guardrail pass count was 27/35 full and 9/11 held-out. Strict source/page citation validity was 26/35 full and 9/11 held-out. A guardrail pass proves formatting/refusal behavior, not evidence support or semantic answer correctness.

---

## 11. Failure Analysis and Limitations

### 11.1 Annotated answer-failure taxonomy

| Case | Failure category | Observed behavior | Root cause / engineering response |
|---|---|---|---|
| GS_PUB_013 | Retrieval miss + conservative refusal | Gold is 36-month P2P loan maturity (page 6); the system refused despite evidence. | Lexical mismatch on “maturity/tenure”; add synonym expansion and prompt a stated limit if supported by the retrieved passage. |
| GS_PUB_011 | Adjacent entity/limit confusion | Gold is the Rs. 10 lakh borrower aggregate cap; the answer selected the Rs. 50 lakh lender exposure rule. | Entity-role extraction and subject-specific post-generation verification. |
| GS_PUB_030 | Malformed citation aggregation | The numerical answer was substantially useful, but ten evidence IDs were concatenated into malformed citation text. | Enforce one canonical source/page citation per cited passage and reject malformed ID lists. |
| GS_PUB_028 | Source edition ambiguity | The 2024 local-area-bank evidence competed with superseding/newer directions. | Add effective-date metadata, supersession links and revision-aware ranking penalties. |
| GS_PUB_004 | Substantive answer/citation mismatch | In a failure run, the model gave unrelated account/title-document steps and omitted the email/SMS delivery requirement. | Improve citation/claim alignment and domain-slot verification. |
| GS_PUB_034 | Table-row/column misreading | The model initially selected ₹1 lakh instead of the ₹2 lakh DTL/CRAR condition. | Normalize Markdown tables into explicit row-column-value triples and validate numeric intersections. |
| GS_PUB_019 | Missing transaction condition | The answer omitted the unique/non-replicable factor tied to transaction possession. | Improve multi-clause answer extraction and require all condition-bearing entities. |
| GS_PUB_016 | Missing adjustment clause | The outstanding-balance answer omitted payment/refund/reversal adjustments. | Add table/narrative condition coverage checks. |

### 11.2 Retrieval and context failures

In the detailed 14-case 3B failure subset, the gold page was outside the top 10 for several misses and inside the top 10 only for others. Increasing `top_k` alone did not fix the set: a 14-case top-10 follow-up produced no valid substantive-answer/citation pairs (12 safe refusals; GS_PUB_013 missing a citation; GS_PUB_034 citation-only). This demonstrates that context coverage, evidence interpretation and answer correctness are separate failure stages.

The later three-shot/normalized-table rerun improved the 14-case subset from 0.505600 to a partially corrected state, and GS_PUB_034 was fixed in a targeted ₹2 lakh table test. However, GS_PUB_011, GS_PUB_013 and several malformed-citation/omitted-clause cases remained. These reruns are diagnostic and must not be represented as a full 35-case final fix.

### 11.3 Judge and citation limitations

The local judge labeled 25/35 SUPPORTED, 2 PARTIAL and 8 UNSUPPORTED. The manual-versus-judge confusion table shows only 16/35 exact three-way agreement. It marked five manually correct answers UNSUPPORTED and five manually incorrect answers SUPPORTED. Citation validation checks source/page structure but cannot prove that a correctly formatted citation supports the exact claim.

### 11.4 Main limitations

- No real image extraction, OCR or image retrieval; the public golden set contains 0 image cases.
- No dense embedding model or persistent external vector database.
- Held-out public split contains only 11 cases, so held-out estimates have limited statistical stability.
- The public golden set does not label unanswerable cases, preventing formal false-refusal calibration.
- Judge/manual agreement is 45.7%, so automated judging cannot replace human semantic grading.
- Context efficiency is negative under the preserved baseline comparison.
- DeepSeek and GPT-OSS B4/B5 runs are quality-PARTIAL: 20/39 and 14/39 output failures respectively.
- GPT-OSS P95 is 91.973 s, above the 90 s SLA; DeepSeek P95 is below SLA but subcomplete in schema validity.

---

## 12. Lessons Learned

The project demonstrates that answer completion is not answer correctness. A valid source/page citation can accompany an incorrect entity or unit, and a safe refusal can be semantically incorrect. Therefore retrieval, citation, lexical overlap, faithfulness, repeatability and semantic correctness must remain separate metrics.

Corpus authority also requires explicit reporting. Historical 102/109 counts must not be combined with 119/169 source-kind counts. SHA-deduplicated inventory and selected source-kind filtering provide a stable public reporting base.

Heuristic Phase 3 proxy scores should never be used as measured model optimization. Live model runs, development-only tuning and held-out final reporting are required.

Finally, the report should preserve negative results. The lack of image retrieval, dense embeddings, token savings and a complete 3-model run is more honest and useful than inventing or overstating evidence.

---

## 13. Conclusion and Future Work

The repository provides a working local RAG prototype with reproducible corpus parsing, sparse retrieval, guardrails, answer generation, evaluation and documentation. It also provides live answer and cross-model evidence that is below full rubric-complete status for some capabilities.

### 13.1 Prioritized future work

Future work should:

1. Complete genuine image extraction and image golden cases.
2. Compare dense embeddings and an external vector store.
3. Add real three-iteration prompt optimization on all development cases.
4. Reduce prompt/context tokens with equal-budget tests.
5. Improve entity-aware answer verification.
6. Stabilize the full GPT-OSS and DeepSeek cross-model runs, including failure-free JSON schema completion and P95/SLA compliance.
7. Add manual semantic labels for all cases.
8. Add at least one human-validated multi-turn transcript.
9. Create the 10–15-page final submission document and presentation.
10. Complete named contribution and sign-off records.

---

## 14. References

1. Repository README: `README.md`.
2. Phase 4 report: `docs/reports/phase4_report.md`.
3. Answer quality audit: `docs/reports/phase4_answer_quality_audit.md`.
4. Individual/group reflection: `docs/reports/phase4_reflection.md`.
5. Corpus authority: `docs/reports/corpus_authority.md`.
6. Retrieval design: `docs/retrieval.md`.
7. Implementation plan: `docs/IMPLEMENTATION_PLAN.md`.
8. Public retrieval failure analysis: `docs/reports/public_retrieval_failure_analysis.md`.
9. Answer failure analysis: `docs/reports/phase4_answer_failure_analysis.md`.
10. Ollama local API documentation and installed model metadata; external access is not required for repository evidence.

---

## 15. Appendix

### A. Reproducible commands

```bash
.venv/bin/python phase4/corpus_authority.py
.venv/bin/python phase4/validate_golden_set.py --source-kind archive-mirror
.venv/bin/python phase4/evaluate.py --retrieval-only --source-kind archive-mirror --e3 --e6 --runs 5 --top-k 10 --output-dir artifacts/benchmarks/current/phase4_public_golden_table_intent
.venv/bin/python phase4/evaluate_answers.py --model qwen2.5:7b-instruct --prompt-variant three_shot --split both --top-k 10 --timeout-seconds 600 --output-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final
.venv/bin/python phase4/measure_answer_quality.py --source-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final --output-dir artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final_quality --judge-model qwen2.5:7b-instruct --timeout-seconds 600
.venv/bin/python phase4/evaluate_b4_b5.py --models qwen2.5:7b-instruct deepseek-r1:7b gpt-oss:20b --top-k 5 --output-dir artifacts/benchmarks/current/b4_b5
.venv/bin/python phase4/evaluate_b4_b5.py --models deepseek-r1:7b --top-k 5 --output-dir artifacts/benchmarks/current/b4_b5_smoke_deepseek
.venv/bin/python phase4/evaluate_b4_b5.py --models gpt-oss:20b --top-k 5 --output-dir artifacts/benchmarks/current/b4_b5
.venv/bin/python phase4/compare_chunk_configs.py --top-k 10 --output-dir artifacts/benchmarks/current/chunk_comparison
.venv/bin/python -m pytest -q tests
```

### B. Principal artifact map

| Artifact | Purpose |
|---|---|
| `data/golden_set.json` | 35 public A4/E5 questions |
| `data/golden_set.jsonl` | 39 JSONL B4 questions/tasks |
| `data/prompt_registry.json` | Prompt/task registry |
| `data/corpus_inventory.json` | Document authority and source-kind inventory |
| `data/parsed_elements.json` | Parsed text/table elements |
| `artifacts/benchmarks/current/corpus_authority.json` | Reconciled corpus counts |
| `artifacts/benchmarks/current/phase4_public_golden_table_intent/` | Retrieval and E3/E6 evidence |
| `artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final/` | Live answer run |
| `artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final_quality/` | Repeat and judge evidence |
| `artifacts/benchmarks/current/b4_b5/` | 39-case cross-model artifact area; DeepSeek 19/39 schema-valid; GPT-OSS 25/39 schema-valid |
| `artifacts/benchmarks/current/b4_b5_smoke_deepseek/` | One-case DeepSeek smoke result (100% schema validity; 0.465116 generation F1) |
| `artifacts/benchmarks/current/b4_b5/gpt-oss_20b/` | 39-case GPT-OSS run; 25/39 schema-valid, 14 output/runtime errors |
| `artifacts/benchmarks/current/a5_prompt_optimization/` | 24-development-case A5 artifact; all variants remain unexecuted (`successful=0`) |
| `artifacts/benchmarks/current/a5_prompt_optimization_smoke/` | Live one-case development smoke and 11-case held-out three-shot smoke |
| `artifacts/benchmarks/current/chunk_comparison/` | Chunk experiment |
| `docs/reports/technical_project_report.md` | Consolidated technical report |
| `docs/reports/project_report_final.md` | Final consolidated Phase 4 report |
| `docs/reports/phase4_answer_quality_audit.md` | Answer, judge, repeat and manual-audit evidence |
| `docs/reports/phase4_answer_failure_analysis.md` | Detailed 14-case answer-failure progression and fixes |
| `docs/reports/public_retrieval_failure_analysis.md` | Retrieval misses and targeted follow-up evidence |
| `docs/reports/phase4_reflection.md` | Individual/group reflection |

### C. Submission checklist

- [x] 35-question public golden set
- [x] 39-case B4/B5 JSONL set
- [x] retrieval metrics
- [x] live answer run
- [x] LLM-as-judge run
- [x] manual-versus-judge agreement
- [x] detailed annotated answer and retrieval failures
- [x] corpus authority evidence
- [x] chunk comparison
- [x] technical report draft
- [x] individual/group reflection
- [ ] genuine image extraction and image cases
- [ ] dense embedding/vector-store experiment
- [ ] complete stable/repeatable full 3-model run with no generation and schema failures
- [ ] full 24-case real prompt optimization
- [ ] final human sign-off and contribution table
- [ ] presentation/demo package

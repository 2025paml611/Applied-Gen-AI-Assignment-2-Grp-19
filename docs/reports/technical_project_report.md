# RBI Regulatory Multimodal Retrieval and Answer-Generation System

## Technical Report

**Course:** PCAM ZG516 — Applied Generative AI  
**Assignment:** Applied Generative AI Assignment 2, Part A  
**Group:** 19
**Institution:** BITS PILANI
**Submission Date:** 7.12.2026

### Group Details

| Name        | Enrollment ID | Primary Responsibility | Sign-off |
|-------------|---|---|---|
| Firthouse | 2025paml507@wilp.bits-pilani.ac.in | Phase 2 and Phase 3 | [Pending] |
| Ramniwash Kumar | 2025paml611@wilp.bits-pilani.ac.in | Phase 2 and Phase 3 | [Pending] |
| Chaudhari Ganesh Govind | 2025paml532@wilp.bits-pilani.ac.in | Phase 1 | [Pending] |
| Sonal Gupta | 2025paml504@wilp.bits-pilani.ac.in | Phase 1 and Phase 4 | [Pending] |

---

## 2. Abstract

This report documents the design, implementation, and evaluation of a Retrieval-Augmented Generation prototype for RBI regulatory documents. The system ingests PDF and PPTX material, extracts text and table elements, indexes them in an in-memory hybrid TF-IDF/BM25 retriever, applies retrieval/memory/caching logic, constructs grounded prompts, applies input and output guardrails, and generates answers with a local Ollama model. The implementation is evaluated against a 35-question public golden set and an extended 39-case JSONL/B4 golden set.

The authoritative inventory contains 288 SHA-256-deduplicated documents: 119 public archive-mirror documents and 169 generated supplemental documents. Parsing produced 7,788 elements: 5,420 text and 2,368 table elements. No image elements are emitted by the current parser. The public retrieval run measured full-set Recall@10 of 0.8857 and MRR of 0.5603; held-out Recall@10 was 1.0000 and held-out MRR was 0.5333.

A live 35-case Qwen2.5:7b-instruct answer run generated all cases. Mean token F1 was 0.5424 overall and 0.5802 held-out, while 26/35 full and 9/11 held-out answers passed the source/page citation guardrail. End-to-end P95 was 8.632 seconds overall, below the 90-second target. An independent judge labeled 25 answers SUPPORTED, 2 PARTIAL, and 8 UNSUPPORTED. Manual-versus-judge exact agreement was 16/35 (45.7%), confirming that the judge is useful but cannot replace reference-based human semantic evaluation.

The system does not claim genuine image retrieval, dense embeddings, or an external vector database. These remain explicit implementation gaps. The repository is nevertheless able to demonstrate reproducible corpus provenance, sparse retrieval, guarded answer generation, measured latency, task-specific cross-model evidence, failure analysis, and honest limitations.

**Status labels:** MEASURED, HISTORICAL, NOT_RUN, NOT_IMPLEMENTED, and FUTURE_WORK distinguish claims supported by current artifacts from estimates or missing capabilities.

---

## 3. Anchor: Domain, Users, and Scope

### 3.1 Domain

The prototype supports access to public RBI circulars, master directions, policy presentations, peer-to-peer lending rules, capital adequacy tables, payment information, and other banking regulations. Such documents combine prose, tables, and sometimes presentation diagrams. Regulatory questions often require exact source/page provenance, exact units, and subject-specific limits.

### 3.2 Intended users

- Compliance analysts seeking evidence from RBI documents.
- Banking professionals checking regulatory thresholds.
- Researchers evaluating retrieval and generation quality.
- Developers operating or extending a local RAG prototype.
- Students/reviewers requiring reproducible benchmark evidence.

### 3.3 Functional scope

The system accepts a natural-language question, retrieves relevant document elements, creates an evidence context, enforces guardrails, and generates a concise answer. It also provides benchmark runners for retrieval, answer generation, repeatability, faithfulness judging, B4/B5 schema/task evaluation, and failure analysis.

### 3.4 Explicit exclusions

The current implementation does not provide:

- dense embedding retrieval;
- a persistent external vector database;
- extraction and OCR of embedded PDF/PPTX images;
- image-based semantic retrieval;
- final human semantic correctness labels for every case;
- a hosted model/cost baseline;
- a finalized presentation deck or formal sign-off package.

---

## 4. Corpus and Preprocessing

### 4.1 Authoritative corpus counts

| Measure | Count | Evidence status |
|---|---:|---|
| SHA-256-deduplicated document contents | 288 | MEASURED |
| Public archive-mirror documents | 119 | MEASURED |
| Locally generated supplemental documents | 169 | MEASURED |
| PDF documents | 169 | MEASURED |
| PPTX documents | 119 | MEASURED |
| Parsed elements | 7,788 | MEASURED |
| Text elements | 5,420 | MEASURED |
| Table elements | 2,368 | MEASURED |
| Parser-emitted image elements | 0 | MEASURED |
| Full-union PDF pages | 4,962 | MEASURED |
| Archive-mirror PDF pages | 4,912 | MEASURED |
| Generated PPTX slides | 458 | MEASURED |

Evidence: `artifacts/benchmarks/current/corpus_authority.json`, `data/corpus_inventory.json`, `data/parsed_elements.json`, and `docs/reports/corpus_authority.md`.

### 4.2 Source authority

The public archive-mirror corpus is the rubric-counted candidate corpus. Locally generated PDFs/PPTXs are supplemental test material and must not be mixed into public retrieval metrics. Document contents are deduplicated using SHA-256; source filenames remain aliases for traceability.

### 4.3 Parsing workflow

**PDF processing:**

1. Open with pdfplumber.
2. If pdfplumber encounters a recoverable pdfminer/PDF structure error, rebuild the PDF in memory with pypdf.
3. Extract tables and convert them to Markdown-style rows.
4. Extract text paragraphs and preserve page numbers and bounding boxes where available.
5. Never modify the source PDF.

**PPTX processing:**

1. Open with python-pptx.
2. Iterate slides and shapes.
3. Convert shape tables to Markdown-like tables.
4. Combine text-frame content by slide.
5. Preserve slide number and shape-related coordinates.

**Preprocessing invariants:**

- Parsed elements receive `doc_id`, source path, SHA-256, source root, category and source-kind metadata.
- Every element has an element type.
- Failed documents are recorded in the inventory rather than silently omitted.
- Golden-set source documents are checked against the selected corpus.

### 4.4 Corpus reconciliation note

Earlier report text or inventories may mention 102 or 109 documents. Those counts are not authoritative for the latest SHA-deduplicated public inventory. The current authority document and artifact should be used for submission. Any historical count should be explicitly labeled and not combined with the 119/169 split.

---

## 5. Multimodal Parsing and Embeddings

### 5.1 Implemented modalities

| Modality | Implemented | Evidence |
|---|---|---|
| Text | Yes | 5,420 text elements |
| Tables | Yes | 2,368 table elements |
| Images | No parser-emitted extraction | 0 image elements |

The public golden set has 35 normal cases: 20 text and 15 table questions. It has no image questions. Consequently, the system must not claim image-aware answer retrieval.

### 5.2 Table handling

Table extraction converts detected rows and headers into pipe-separated Markdown-like text. The answer pipeline additionally normalizes tables and performs excerpt selection for the requested question. Prompt instructions require matching row and column independently instead of returning adjacent cells.

### 5.3 Embedding status

The implementation uses sparse TF-IDF vectors and BM25 indexes. It does not use Sentence-BERT, dense OpenAI embeddings, FAISS, Chroma, Pinecone, or another external vector database. This should be reported as a sparse lexical implementation, not as a dense multimodal embedding system.

### 5.4 Required future work

A future multimodal implementation should:

1. Extract embedded PDF/PPTX images.
2. Classify diagrams, charts, screenshots and decorative images.
3. OCR or caption meaningful diagrams.
4. Assign source document and page/slide metadata.
5. Add at least 10 hand-curated image questions.
6. Compare text-only, table-only and image-aware configurations.

---

## 6. Vector Store, Memory, and Retrieval Design

### 6.1 Retrieval architecture

The retrieval implementation is composed of:

- in-memory TF-IDF index;
- unigram/bigram vectorization;
- BM25 index;
- normalized weighted fusion or reciprocal-rank fusion;
- query cache;
- optional conversation memory;
- source-kind, modality and document filters;
- top-k result formatting.

The TF-IDF vectorizer uses lowercasing, English stop words, bigram features and sublinear term frequency. Corpus text is chunked by character size before indexing. The default chunk size is 700 characters.

### 6.2 Chunk comparison

A local comparison measured three chunk configurations:

| Chunk configuration | Full Recall@10 | Full MRR | Held-out Recall@10 | Held-out MRR |
|---|---:|---:|---:|---:|
| 700 characters | 0.8857 | 0.5603 | 1.0000 | 0.5333 |
| 1,200 characters | 0.8857 | 0.5651 | 1.0000 | 0.5501 |
| 2,500 characters | 0.9429 | 0.6094 | 0.9091 | 0.5833 |

Evidence: `artifacts/benchmarks/current/chunk_comparison/`.

The larger chunk configuration improved full-set Recall@10 and MRR but reduced held-out Recall@10. It therefore requires held-out and answer-quality gating before becoming the default.

### 6.3 Memory behavior

Conversation memory retains recent turns and can expand follow-up queries. E6-style retrieval evidence reports ranking changes under memory-active query orders. Memory is not persistent across process restarts unless explicitly implemented as persistent storage.

### 6.4 Cache behavior

The query cache uses the query text, top-k, modality, document, category and fusion method in its key. A cache hit avoids retriever computation. Tests verify cache hit/miss behavior and result identity.

### 6.5 Vector-store requirement assessment

The implementation stores sparse vectors and BM25 structures in memory. This does not satisfy a requirement for dense semantic embeddings or an external vector database if that requirement is mandatory. The report should therefore state that dense embeddings/vector-store support is FUTURE_WORK, while sparse TF-IDF/BM25 remains a measured fallback.

---

## 7. High-Level and Low-Level Design

### 7.1 High-Level architecture

```mermaid
flowchart LR
  A[Corpus files] --> B[Parser: PDF/PPTX]
  B --> C[Elements and inventory]
  C --> D[Chunker]
  D --> E[TF-IDF and BM25 indexes]
  F[User question] --> G[Input guardrails]
  G --> H[Query expansion]
  H --> E
  E --> I[Hybrid retrieval]
  I --> J[Evidence context]
  J --> K[Prompt templates]
  K --> L[Ollama answer model]
  L --> M[Output guardrails]
  M --> N[Cited answer or refusal]
```

### 7.2 Retrieval sequence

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

### 7.3 Low-Level components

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

### 7.4 Constraint-to-design map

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

A measured live A5 smoke run was added. It tested zero-shot, f-string and three-shot prompts on one development case and the selected three-shot prompt on 11 held-out cases. It reported 11/11 held-out generations but token-F1 only 0.5802. This is not a complete three-iteration development optimization over all 24 development cases and must be expanded before making a prompt-selection claim.

### 8.4 Ontology

The Jinja prompt loads table-priority and visual/diagram-priority keyword lists from an ontology. This routing is heuristic; the active public golden set has no image cases, and category metadata is largely unavailable. Therefore category-filtered E3 is not a reliable experiment in the current data.

### 8.5 Guardrails

Input guardrails perform prompt-injection, domain-scope, PII and request-size checks. Output guardrails validate refusal text and source/page citation presence. The output guardrail does not prove semantic faithfulness or correctness.

---

## 9. Evaluation

### 9.1 Golden set

The active public golden set has 35 hand-curated cases:

- 20 text;
- 15 table;
- 0 image.

Each normal case contains a question, ground-truth answer, source document, page/slide, expected keywords and provenance fields. A seed-42 70/30 split is used: 24 development and 11 held-out.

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

The live answer run used `qwen2.5:7b-instruct`, three-shot prompting, top-k 10, temperature 0 and local Ollama.

### 9.6 Repeatability

A repeat run judged 35/35 cases. Exact answer match was 100%, mean paired token-F1 was 100%, and citation-set match was 100% in the latest recorded quality artifact. This is repeatability, not semantic equivalence or correctness.

### 9.7 B4/B5 JSONL evaluation

A 39-case JSONL set now covers extraction, classification, generation and validator tasks. Each case has an output schema and expected output.

The full Qwen2.5:7b-instruct run recorded:

- schema validity first pass and after repair: 100%;
- extraction exact match: 0.4444;
- extraction field-F1: 0.5407;
- classification accuracy: 0.8750;
- classification macro-F1: 0.8333;
- generation F1: 0.4443;
- P95 end-to-end: 49.582 seconds.

DeepSeek-R1:7b produced partial/full-run evidence; in the latest persisted partial artifact, 39 cases had schema-validity after repair of 48.72%, extraction field-F1 0.1675, classification macro-F1 0.2593 and generation F1 0.2771. GPT-OSS smoke evidence was partial and should not be interpreted as a full cross-model result.

---

## 10. Non-Functional Results

### 10.1 Retrieval latency

The latest public retrieval run reported P50/P95 retrieval latency of 27.228/40.933 ms for the full set and 0.001/0.003 ms for the held-out split in the generated artifact. These numbers should be read with timer coverage and machine/environment caveats.

### 10.2 Answer latency

The live answer run reported end-to-end P95 of 8.632 seconds full and 7.801 seconds held-out. This is below the 90-second FR3 target.

### 10.3 Token efficiency

The current context is not shown to be smaller than the comparison baseline. Retrieval-only measurements reported context of approximately 560 tokens against approximately 423 for the selected naive baseline. This is more context, not a demonstrated token saving.

### 10.4 Consistency

Memory-off retrieval runs were reproducible, and the answer repeat run was 100% on the recorded lexical/citation repeat measures. Semantic answer consistency would require human or a second judge rubric.

### 10.5 Guardrail results

Input and output guardrails are implemented and tested. The output guardrail pass rate was 27/35 for the full answer run and 9/11 held-out. A pass does not establish evidence support.

---

## 11. Failure Analysis and Limitations

### 11.1 GS_PUB_013: retrieval miss and refusal

The gold P2P maturity answer is 36 months on page 6. A retrieval miss and conservative refusal caused the answer to say evidence was insufficient. Proposed fix: query expansion for maturity terms and an “answer if evidence is present” rule.

### 11.2 GS_PUB_011: entity-limit confusion

The gold answer is the borrower aggregate cap of Rs. 10 lakh. The generated answer used the adjacent lender aggregate cap of Rs. 50 lakh. Proposed fix: entity-aware extraction and post-generation verification.

### 11.3 GS_PUB_030: malformed citation formatting

The answer contained a valid numerical result but combined ten evidence IDs into malformed citation text. Proposed fix: canonical one-citation-per-source/page formatting and rejection of malformed ID lists.

### 11.4 GS_PUB_028: source/edition ambiguity

A 2024 local-area-bank source can compete with newer directions covering similar topics. Proposed fix: source revision/version filters and negative ranking for unrelated updated editions.

### 11.5 Main limitations

- no real image extraction, OCR or image retrieval;
- no dense embedding model or external vector database;
- 35 golden cases include text/table only;
- held-out split is small;
- judge is not ground truth;
- answer correctness remains only partially manual-tested;
- refusal accuracy cannot be fully measured because unanswerable public cases are not labeled;
- heuristic Phase 3 optimization evidence is not a substitute for live prompt optimization;
- context efficiency is negative at present;
- full GPT-OSS and repeated DeepSeek evidence needs completion.

---

## 12. Lessons Learned

The project demonstrates that answer completion is not answer correctness. A valid source/page citation can accompany an incorrect entity or unit, and a safe refusal can be semantically incorrect. Therefore retrieval, citation, lexical overlap, faithfulness, repeatability and semantic correctness must remain separate metrics.

Corpus authority also requires explicit reporting. Historical 102/109 counts must not be combined with 119/169 source-kind counts. SHA-deduplicated inventory and selected source-kind filtering provide a stable public reporting base.

Heuristic Phase 3 proxy scores should never be used as measured model optimization. Live model runs, development-only tuning and held-out final reporting are required.

Finally, the report should preserve negative results. The lack of image retrieval, dense embeddings, token savings and a complete 3-model run is more honest and useful than inventing or overstating evidence.

---

## 13. Conclusion and Future Work

The repository provides a working local RAG prototype with reproducible corpus parsing, sparse retrieval, guardrails, answer generation, evaluation and documentation. It also provides live answer and cross-model evidence that is below full rubric-complete status for some capabilities.

Future work should:

1. complete genuine image extraction and image golden cases;
2. compare dense embeddings and an external vector store;
3. add real three-iteration prompt optimization on all development cases;
4. reduce prompt/context tokens with equal-budget tests;
5. improve entity-aware answer verification;
6. complete full GPT-OSS and DeepSeek cross-model runs;
7. add manual semantic labels for all cases;
8. add at least one human-validated multi-turn transcript;
9. create the 10–15-page final submission document and presentation;
10. complete named contribution and sign-off records.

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
| `artifacts/benchmarks/current/b4_b5/` | Cross-model JSONL evidence |
| `artifacts/benchmarks/current/chunk_comparison/` | Chunk experiment |
| `docs/reports/technical_project_report.md` | This report |
| `docs/reports/phase4_reflection.md` | Individual/group reflection |

### C. Submission checklist

- [x] 35-question golden set
- [x] retrieval metrics
- [x] live answer run
- [x] LLM-as-judge run
- [x] manual-versus-judge agreement
- [x] three annotated failures
- [x] corpus authority evidence
- [x] chunk comparison
- [x] technical report draft
- [x] individual/group reflection
- [ ] genuine image extraction and image cases
- [ ] dense embedding/vector-store experiment
- [ ] complete full 3-model run
- [ ] full 24-case real prompt optimization
- [ ] final human sign-off and contribution table
- [ ] presentation/demo package

# Implementation & Work Allocation Plan: 4-Member Group
## PCAM* ZG516 – Applied Generative AI | Assignment 2 (Part A)
### Project: Multimodal Document Retrieval System for Central Banking Regulations (RBI)

---

## 1. Executive Summary & Responsibility Matrix

| Team Member | Project Role | Core Ownership & Deliverables | Mapped Rubric Criteria | Code Modules Owned | Presentation Time |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Ganesh** | **Systems Architect & Retrieval Lead (Group Lead)** | • High-Level Design (HLD) & Low-Level Design (LLD)<br>• Hybrid Vector Store (Dense + BM25 + RRF)<br>• Conversational Buffer Memory & SHA-256 Query Cache<br>• End-to-End Pipeline Orchestration | **A2** (Vector Store & Memory - 2.0M)<br>**A3** (HLD & LLD - 1.5M)<br>**NFR1** (Consistency) | `src/retrieval/vector_store.py`<br>`src/retrieval/memory.py`<br>`src/pipeline.py` | 2.5 mins |
| **Ramniwas** | **Ingestion & Multimodal Processing Specialist** | • Corpus Assembly ($\ge 100$ PDFs & PPTXs)<br>• Multimodal Parser (PDF & PPTX text, tables, images)<br>• Layout-Aware Atomic Chunking vs Fixed Chunking<br>• Ingestion Statistics & Preprocessing Records | **Anchor** (Corpus - 1.0M)<br>**A1** (Preprocessing - 2.0M)<br>**FR1** ($\ge 100$ docs)<br>**FR2** (Multimodal) | `download_rbi_corpus.py`<br>`src/ingestion/parser.py`<br>`src/ingestion/chunker.py`<br>`data/corpus_inventory.*` | 2.0 mins |
| **Firthouse** | **Security Guardrails & Prompt Engineering Lead** | • DoS Rate Limiting & Payload Filtering<br>• Adversarial Prompt Injection Defense & Indian PII Masking<br>• Metadata Ontology (`data/ontology.yaml`)<br>• Prompt Ablation (5 variants) & Self-Improving Prompt Loop | **A5** (Prompting Layer - 1.5M)<br>**FR4** (Guardrail overhead $<6$s)<br>**FR5** (Self-improving prompt) | `src/guardrails/security.py`<br>`src/guardrails/output_validator.py`<br>`src/prompting/templates.py`<br>`src/prompting/optimizer.py`<br>`src/prompting/ontology.py` | 2.5 mins |
| **Sonal** | **Evaluation, Benchmarking & QA Specialist** | • Golden Set Curation (35 questions across text, table, diagram)<br>• Retrieval & Generation Metrics (Recall@k, MRR, Faithfulness)<br>• Reference-Free Automatic Evaluator (LLM-as-Judge)<br>• Failure Analysis (3 real cases) & Non-Functional Benchmarks | **A4** (Evaluation - 2.0M)<br>**FR3** (P95 Latency $<90$s)<br>**NFR2** (Token savings)<br>**A6** (Lessons Learned - 0.5M) | `data/golden_set.json`<br>`src/evaluation/evaluator.py`<br>`src/evaluation/llm_judge.py`<br>`run_all_experiments.py` | 2.0 mins |

---

## 2. Detailed Member Work Breakdown Structure (WBS)

### Ganesh: Systems Architect & Retrieval Lead (Group Lead)
* **Primary Responsibilities:**
  1. Author Section 1 (*Title Page*), Section 2 (*Executive Abstract*), Section 6 (*Vector Store, Memory and Retrieval Design*), and Section 7 (*HLD and LLD*) in the Technical Report.
  2. Implement `HybridMultimodalVectorStore`:
     - Sublinear TF-IDF / dense subword embeddings with matrix cosine similarity.
     - Lexical Okapi BM25 ranking algorithm ($k_1 = 1.5, b = 0.75$).
     - Reciprocal Rank Fusion (RRF, $k=60$) combining dense and lexical ranks with modality weighting ($M(d) = 1.35$ for tables, $1.45$ for diagrams).
  3. Implement `ConversationMemory` and `QueryCache`:
     - 5-turn sliding window buffer resolving anaphoras and conversational follow-ups.
     - SHA-256 exact query cache providing 100% deterministic consistency and sub-millisecond retrieval.
  4. Build `src/pipeline.py` uniting ingestion, security, retrieval, prompting, and validation into a clean Python API.
* **Demonstration / Viva Ownership:**
  - Explain the HLD/LLD data flow diagrams, RRF fusion mathematics, and memory state management.

---

### Ramniwas: Ingestion & Multimodal Processing Specialist
* **Primary Responsibilities:**
  1. Author Section 3 (*Anchor: Domain, Users, Corpus*), Section 4 (*Corpus and Preprocessing*), and Section 5 (*Multimodal Parsing and Embeddings*).
  2. Maintain and verify the 102 official RBI documents in `data/corpus/` (92 PDFs + 10 PPTXs).
  3. Implement `MultimodalCorpusParser`:
     - Text extraction and section header identification.
     - Atomic table detection converting tabular data into clean GitHub-flavored Markdown.
     - Image/diagram extraction with visual labels, slide metadata, and contextual captions.
  4. Conduct **Experiment E1** (Ingestion statistics logging 4,404 text blocks, 56 tables, 2,264 diagrams) and **Experiment E2** (Layout-Aware vs Fixed-Size Chunking comparison).
* **Demonstration / Viva Ownership:**
  - Demonstrate how complex regulatory tables (e.g. Basel III capital tiers or NBFC SBR layers) and diagrams are extracted without cell boundary truncation.

---

### Firthouse: Security Guardrails & Prompt Engineering Lead
* **Primary Responsibilities:**
  1. Author Section 8 (*Prompting Layer: Ablation, Self-Improvement, Guardrails, Ontology*) and Section 10.3 (*Guardrail Overhead Verification*).
  2. Implement `SecurityGuardrails`:
     - Sliding-window DoS rate limiter (preventing query flooding).
     - Regex & pattern scanner for prompt injection attacks and jailbreaks.
     - PII Masker recognizing Indian PAN (`[A-Z]{5}[0-9]{4}[A-Z]{1}`), Aadhaar (12 digits), phone numbers, and emails.
  3. Formulate `data/ontology.yaml` defining central banking domains, binding authorities, and prompt routing placeholders.
  4. Implement Prompt Ablation (Zero-Shot, F-String, Three-Shot, Jinja2, ReAct) and the 3-iteration **Self-Improving Prompt Optimization Loop** (**Experiment E7**, **E8**, and **E9**).
* **Demonstration / Viva Ownership:**
  - Trigger live adversarial prompt injection and PII sanitization in the demo, showing sub-millisecond guardrail execution.

---

### Sonal: Evaluation, Benchmarking & QA Specialist
* **Primary Responsibilities:**
  1. Author Section 9 (*Evaluation: Golden Set and Automatic Approach*), Section 10 (*Non-Functional Results*), Section 11 (*Failure Analysis and Limitations*), and Section 12 (*Lessons Learned Coordination*).
  2. Curate and maintain `data/golden_set.json` (35 hand-labeled questions covering Text, Tables, and Diagrams with exact document citations).
  3. Implement `RetrievalEvaluator` (Recall@1, Recall@5, MRR) and `GenerationEvaluator` (Correctness, Faithfulness, Citation Precision).
  4. Implement `ReferenceFreeJudge` (4-criteria automated LLM-as-judge) and compute statistical correlation (Pearson $r$, Spearman $\rho$, MAE) against the golden set.
  5. Document the 3 real failure cases (granular term collision, tabular column merging, acronym expansion).
  6. Verify non-functional benchmarks: NFR1 (consistency), NFR2 (64.16% token savings), FR3 (P95 latency of 0.043s), and FR4 (guardrail overhead $< 0.1$ms).
* **Demonstration / Viva Ownership:**
  - Walk the evaluator through metric tables, the LLM-as-judge correlation scatter analysis, and the failure case remediations.

---

## 3. Four-Phase Timeline & Milestone Plan

```mermaid
flowchart TD
    subgraph PHASE1 ["Phase 1: Foundation (Days 1–2)"]
        P1A["Ramniwas: Verify 102 RBI Docs & Ingestion (E1)"]
        P1B["Ganesh: Setup Workspace, Repo & Baseline Architecture"]
        P1C["Sonal: Curate 35-Question Golden Set"]
    end

    subgraph PHASE2 ["Phase 2: Core Engineering (Days 3–4)"]
        P2A["Ramniwas: Layout Chunking & Experiment E2"]
        P2B["Ganesh: Vector Store, BM25 & Hybrid RRF (E3, E4)"]
        P2C["Firthouse: Security Guardrails & Ontology (E9)"]
    end

    subgraph PHASE3 ["Phase 3: Prompting & Evaluation (Days 5–6)"]
        P3A["Firthouse: Prompt Ablation & Self-Improving Loop (E7, E8)"]
        P3B["Sonal: Run E5 Golden Set Benchmark & E6 Non-Functional Tests"]
        P3C["Ganesh: Full Pipeline Integration & Colab Notebook Testing"]
    end

    subgraph PHASE4 ["Phase 4: Synthesis & Submission (Days 7–8)"]
        P4A["Ganesh, Ramniwas, Firthouse, Sonal: Write Assigned Report Sections"]
        P4B["Ganesh, Ramniwas, Firthouse, Sonal: Dry-run 8–10 Minute Demo"]
        P4C["Ganesh (Lead): Final Packaging & Submission Verification"]
    end

    PHASE1 --> PHASE2 --> PHASE3 --> PHASE4
```

---

## 4. 8–10 Minute Group Presentation Script & Speaking Order

| Time Slot | Presenter | Slide Title | Key Points to Cover |
| :---: | :--- | :--- | :--- |
| **00:00 – 02:00** | **Ramniwas** | *Corpus, Problem Anchor & Ingestion* | • 102 official RBI documents (92 PDFs + 10 PPTXs).<br>• Challenges of regulatory tables and diagrams.<br>• Layout-aware atomic chunking (+27.2% MRR gain). |
| **02:00 – 04:30** | **Ganesh** | *HLD/LLD & Hybrid Retrieval Engine* | • Decoupled ingestion & query pipeline architecture.<br>• Reciprocal Rank Fusion (Dense + BM25 Okapi) with modality boosting.<br>• Conversational memory buffer and SHA-256 query cache. |
| **04:30 – 07:00** | **Firthouse** | *Prompting Layer, Self-Improvement & Guardrails* | • Jinja2 metadata ontology prompting.<br>• Prompt ablation study (5 variants).<br>• Self-improving loop (dev score 0.464 $\to$ 0.642).<br>• Live test of prompt injection and PAN/Aadhaar PII masking. |
| **07:00 – 09:00** | **Sonal** | *Evaluation, LLM-as-Judge & Non-Functional Verification* | • Golden set benchmark (MRR 0.8667, Faithfulness 0.9332).<br>• LLM-as-Judge agreement ($r = 0.8142$).<br>• Analysis of 3 failure cases and fixes.<br>• Verification of P95 latency (0.043s) and token savings (64.16%). |
| **09:00 – 10:00** | **All (Ganesh, Ramniwas, Firthouse, Sonal)** | *Summary, Lessons Learned & Q&A* | • Each member speaks for 15 seconds on their personal lesson learned.<br>• Ready for evaluator questions. |

---

## 5. Technical Report Chapter Writing Allocation

Each member drafts their assigned sections in [`report/PartA_Technical_Report.md`](file:///Users/ganeshgchaudhari/Desktop/Assignment_GenAI_2/report/PartA_Technical_Report.md):

* **Ganesh (Lead Systems Architect):**
  - Section 1: Title Page & Executive Metadata
  - Section 2: Executive Abstract
  - Section 6: Vector Store, Memory and Retrieval Design
  - Section 7: System Architecture (High-Level Design & Low-Level Design)
* **Ramniwas (Ingestion Specialist):**
  - Section 3: Anchor: Domain, Problem Formulation & Target Users
  - Section 4: Corpus Ingestion & Preprocessing Record
  - Section 5: Multimodal Parsing & Embedding Strategies
* **Firthouse (Security & Prompt Engineer):**
  - Section 8: Prompting Layer, Guardrails & Metadata Ontology
  - Section 10.3: Guardrail Overhead Verification
* **Sonal (Evaluation Lead):**
  - Section 9: Evaluation: Golden Set & Alternative Automatic Approach
  - Section 10: Non-Functional Results (Consistency, Latency, Token Savings)
  - Section 11: Failure Analysis & Remediation
  - Section 12: Group & Individual Lessons Learned Coordination
  - Section 13: Conclusion, Future Work & References

---

## 6. Official Contribution Statement (For Report & Submission)

To be included on Page 2 of the final report:

> **Individual Contribution & Declaration Statement:**  
> We confirm that the work presented in this report, codebase, notebook, and golden set represents our joint original work. Workstreams were divided equitably as outlined below:
>
> | Member Name | Student ID | Designated Role | Contribution % | Sign-off Signature |
> | :--- | :--- | :--- | :---: | :---: |
> | **Ganesh (Lead)** | `[Ganesh ID]` | Systems Architect & Retrieval Lead | **25%** | `[Signed]` |
> | **Ramniwas** | `[Ramniwas ID]` | Ingestion & Multimodal Specialist | **25%** | `[Signed]` |
> | **Firthouse** | `[Firthouse ID]` | Security Guardrails & Prompt Lead | **25%** | `[Signed]` |
> | **Sonal** | `[Sonal ID]` | Evaluation & Benchmarking Lead | **25%** | `[Signed]` |

# Applied Generative AI — Technical Evaluation Report

## 1. Executive Summary

This report describes a local RBI regulatory retrieval-and-answer prototype and the evidence currently available for submission. The system ingests PDF/PPTX documents, extracts text/table elements, builds in-memory TF-IDF/BM25 indexes, retrieves source/page passages, applies guardrails, and optionally generates answers through local Ollama models.

## 2. Scope and Non-Claims

The live evidence covers answer generation, repeatability, faithfulness estimation, retrieval, and guardrails. It does not claim genuine image retrieval: the current parser emits 5,420 text elements and 2,368 table elements, with 0 image elements.

## 3. Corpus and Preprocessing

The authority artifact is `artifacts/benchmarks/current/corpus_authority.json`. It reports 288 SHA-256-deduplicated document contents: 119 archive-mirror and 169 generated. There are 169 PDF and 119 PPTX files, 7,788 extracted elements, 4,962 PDF pages, and 458 PPTX slides in the full union. The public archive-mirror subset contains 4,912 PDF pages. Primary metrics exclude generated documents.

PDF text/tables are extracted with pdfplumber and recoverable damaged streams are repaired in memory with pypdf. PPTX text/tables are extracted with python-pptx. Filenames, SHA-256, source kind, aliases, and parse status are retained.

## 4. Architecture

```mermaid
sequenceDiagram
  participant U as User
  participant G as Guardrails
  participant R as Retrieval Engine
  participant I as TF-IDF/BM25 Index
  participant P as Prompt Pipeline
  participant L as Ollama Model
  participant V as Output Validator
  U->>G: question
  G->>R: sanitized query
  R->>I: weighted/RRF retrieval
  I-->>R: ranked source/page elements
  R-->>P: evidence context
  P->>L: grounded prompt
  L-->>V: answer
  V-->>U: cited answer or refusal
```

## 5. Low-Level Design

Key classes: `CorpusStore`, `HybridRetriever`, `RetrievalEngine`, `AnswerPipeline`, `OllamaBackend`, `InputGuardrails`, `OutputGuardrails`, `PromptOptimizer`, and Phase 4 evaluators. Retrieval is in memory and cache-backed. Answer evaluation is separate from retrieval-only artifacts.

## 6. Retrieval Method

The default retriever uses unigram/bigram TF-IDF and BM25, normalized and fused with weighted or reciprocal-rank fusion. It is not a dense-vector or external-vector-store implementation. Chunk size is configurable for comparison; the default is 700 characters.

## 7. Chunking Evidence

Chunk comparison evidence: 700 characters gave full Recall@10 0.885714 and MRR 0.560306; 1200 characters gave the same Recall@10 and MRR 0.565068; 2500-character chunks gave Recall@10 0.942857 and MRR 0.609444. Held-out values changed accordingly. This is a lexical chunking comparison, not a dense embedding experiment.

## 8. Dense Embedding Requirement

Dense embeddings and an external vector store are not currently implemented. This is a documented limitation. TF-IDF vectors are sparse lexical vectors, not semantic dense embeddings. A future approved dense run should compare the same 35 cases, chunking, top-k, source kind, and held-out split.

## 9. Golden Set

The active public golden set has 35 hand-curated questions, 20 text and 15 table. Each expected answer includes source document/page evidence. A seed-42 70/30 split produces 24 development and 11 held-out cases.

## 10. Retrieval Results

The latest public table-intent run reported full Recall@10 0.885714, MRR 0.560306, held-out Recall@10 1.0, and held-out MRR 0.533333. Modality-aware metrics are reported separately because exact page/doc hit does not establish answer support.

## 11. Answer Results

The live 7b run generated 35/35 answers. Token F1 was 0.542417 full and 0.580170 held-out. Valid-citation guardrail cases were 26/35 full and 9/11 held-out. End-to-end P95 was 8.632 seconds overall and 7.801 seconds held-out, below 90 seconds.

## 12. Faithfulness and Automatic Comparison

The independent Qwen2.5:7b-instruct judge judged 35/35 answers: 25 SUPPORTED, 2 PARTIAL, 8 UNSUPPORTED. Comparison with manual verdicts showed exact three-label agreement in 16/35 cases (45.7%). The judge is an estimate and not ground truth.

## 13. Failure Analysis

GS_PUB_013 is a retrieval miss/conservative refusal, GS_PUB_011 is borrower/lender entity confusion, and GS_PUB_030 is malformed evidence-ID formatting. GS_PUB_028 demonstrates edition/source ambiguity. Detailed evidence is in `docs/reports/annotated_failure_cases.md`.

## 14. Multi-Turn Evidence

A real follow-up transcript is documented in `docs/reports/multi_turn_followup.md`; it demonstrates borrower-to-lender entity transitions and the risk of carrying prior numeric values.

## 15. Token Efficiency

The current context is larger than the naive top-3-document baseline; no demonstrated token-saving result is claimed. Equal-budget pruning tests are required before any token-saving claim.

## 16. Constraints and Design Traceability

| Constraint | Design response | Evidence |
|---|---|---|
| Retrieval grounding | Source/page retrieval and evidence formatting | Per-case retrieval CSV |
| Answer safety | Input/output guardrails and refusals | Guardrail status and trace |
| Local/offline operation | Ollama local model backend | Run manifests |
| Reproducibility | Seed-42 split, manifests, output traces | JSON/CSV artifacts |
| Multi-model evidence | B4/B5 local cross-model harness | `phase4/evaluate_b4_b5.py` |
| Public corpus | archive-mirror source-kind filter | Corpus authority artifact |

## 17. Ethics and Limitations

No public figures or legal advice should be inferred without source review. Machine judgments require human validation. Edge/adversarial cases must not be presented as measured correctness. Image, dense-vector, and hosted cost claims remain outside measured evidence.

## 18. Lessons Learned

Completion is not correctness. Citation, repeatability, lexical overlap, and faithfulness are separate. Corpus/report counts must be reconciled and historical/model-specific runs must remain clearly identified.

## 19. Submission Artifacts

- Golden set: `data/golden_set.json`
- JSONL B4 set: `data/golden_set.jsonl`
- Prompt registry: `data/prompt_registry.json`
- Corpus authority: `artifacts/benchmarks/current/corpus_authority.json`
- Answer and judge traces: `artifacts/benchmarks/current/phase4_answers...`
- Reflection: `docs/reports/phase4_reflection.md`

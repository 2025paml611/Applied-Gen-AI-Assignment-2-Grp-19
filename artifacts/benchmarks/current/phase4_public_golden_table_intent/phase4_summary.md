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
| Full | 0.457143 | 0.771429 | 0.942857 | 0.609524 | 0.688843 |
| Held-out | 0.454545 | 0.727273 | 0.909091 | 0.583333 | 0.661275 |

## Phase 2 baseline sanity check

| Metric | Recorded Phase 2 | Current full run | Status |
|---|---:|---:|---|
| Recall@10 | 0.942857 | 0.942857 | MATCH |
| MRR | 0.689320 | 0.609524 | DIFFER |

The values differ. No forced adjustment was applied; compare corpus state, environment, and ranking/benchmark code.

## Answer-level metrics

| Metric | Status | Reason |
|---|---|---|
| Correctness | NOT_RUN | no LLM backend configured |
| Faithfulness | NOT_RUN | no LLM backend configured |
| Citation accuracy | NOT_RUN | no LLM backend configured |
| Refusal accuracy | NOT_RUN | no LLM backend configured |

No answer quality or LLM latency numbers are claimed in retrieval-only mode.

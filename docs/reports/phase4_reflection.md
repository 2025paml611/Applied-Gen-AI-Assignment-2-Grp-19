# Phase 4 Individual and Group Reflection

## Individual reflection — Sonal Gupta

### My contribution

As owner of Phase 4 evaluation, I assembled the hand-curated public golden set, retrieval and answer evaluation traces, result tables, failure analysis, answer-quality audit, and the final report updates. I also verified that the evidence artifacts correspond to the source run, rather than presenting estimated or Phase 3 prototype values as final measurements.

### What worked

The strongest outcome was making the evaluation evidence reproducible: exact source/page retrieval is reported separately from answer correctness, and all answer runs were stored with their model, prompt, context size, metrics, and timestamps. Running answer generation through the local Ollama backend completed 35 of 35 cases. The repeat run and independent judge also completed 35 of 35 cases.

The live measurements showed that completion is not correctness. For example, citation validation passed for only 26 of 35 answers, while the independent judge found 25 SUPPORTED, 2 PARTIAL, and 8 UNSUPPORTED answers. These are genuinely different measures:

- Token F1 is only lexical overlap.
- The citation guardrail checks source/page presence in retrieved context.
- The LLM judge estimates whether factual claims are supported by context.
- Manual review checks the answer against the question and golden reference.

### What I found difficult

The most difficult part was preventing optimistic interpretations of partial metrics. A citation that validates can still cite the wrong rule, as GS_PUB_011 demonstrates: the source/page pair was valid but the answer confused the lender cap with the borrower cap. Similarly, a refusal can be format-valid while remaining semantically incorrect.

It was also difficult to interpret the judge's disagreement with the manual audit. Exact agreement across three manual-versus-judge categories was only 16/35 (45.7%). The judge marked several clearly correct answers UNSUPPORTED and several incorrect answers SUPPORTED. I therefore recorded the judge as an additional signal and did not present it as ground truth.

### Mistakes and corrective actions

I initially allowed documentation to contain values from earlier prototype or Qwen2.5:3b runs alongside newer Qwen2.5:7b-instruct results. I corrected the audit to identify the actual model recorded in the live run manifest and to label earlier measurements as historical. I also avoided combining retrieval-only `NOT_RUN` answer values with live answer results.

The final run generated all 35 answers successfully, but answer quality remains incomplete for some cases. I did not remove or hide known failures. GS_PUB_013, GS_PUB_011, and GS_PUB_030 remain useful examples of retrieval, entity confusion, and citation-format failures.

### Honest limitations

- The active public golden set has 35 questions: 20 text and 15 table. It has no image questions.
- Genuine image extraction, classification, indexing, and image-based retrieval are not implemented in the parser/evaluator.
- Token F1 and repeat agreement are not semantic correctness measures.
- The independent judge is a local LLM estimate and requires manual verification.
- Refusal accuracy cannot be fully measured because the public golden set does not label unanswerable cases.
- The held-out split is useful for reporting, but 11 held-out cases are too small for a broad claim of generalization.

### What I would improve next

I would add entity-aware answer verification, source/page-aware citation validation, query expansion for missed questions, and a 10-or-more-case image golden set backed by actual image/OCR extraction. I would also add a second independent judge or human semantic labels and report agreement with confidence intervals rather than relying on one judge model.

## Group reflection

### How the work developed

Phase 4 was not an isolated final report. It depended on earlier work in ingestion, retrieval, guardrails, prompt design, corpus provenance, and test infrastructure. This dependency made it necessary to keep Phase 2 retrieval metrics, Phase 3 prompt/guardrail evidence, and Phase 4 answer measurements separate. A retrieval-only pass is evidence of finding the right source/page, while an answer pass is evidence of using that evidence correctly.

### What the group did well

The repository has a traceable workflow: the golden set is validated, results are written to dated/located artifacts, held-out membership is imported from the shared seed-42 split, and report generation reads saved metrics instead of inventing numbers. The group also preserved historical and latest runs rather than overwriting them, which allows comparison between prompt/retrieval experiments.

### Where coordination was insufficient

The project had multiple answer-quality runs using different models and subsets, and this made model names and run summaries easy to mix. Ownership of answer generation, judge execution, and final artifact selection must be explicit in the next submission. Estimated or heuristic Phase 3 values must also remain visibly different from live Phase 4 measurements.

### Group ethical and technical honesty

We did not present the following as completed:

- Image-based retrieval is not claimed.
- Faithfulness is not claimed solely from citation pass rates.
- Judge labels are not claimed as human correctness.
- Repeatability is not claimed as semantic equivalence.
- A model run is not described as correct merely because it completed all cases.

This separation is important because it avoids overstating a system that is demonstrably useful for retrieval and generation but still vulnerable to entity confusion, refusals, malformed citations, and image gaps.

### Shared lessons

The group learned that evaluation should include both automatic and human-readable evidence. Recall@10 and MRR measure retrieval; token F1 measures lexical similarity; citation validation measures formatting/source grounding; an LLM judge estimates faithfulness; and manual review judges reference correctness. No single number answers all of these questions.

## Evidence to support this reflection

- Golden set: `data/golden_set.json`
- Retrieval metrics: `artifacts/benchmarks/current/phase4_public_golden_table_intent/retrieval_metrics.json`
- Retrieval per-case evidence: `artifacts/benchmarks/current/phase4_public_golden_table_intent/per_case_results.csv`
- Answer run: `artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final/`
- Judge/repeat run: `artifacts/benchmarks/current/phase4_answers_qwen2_5_3b_three_shot_top10_final_quality/`
- Answer audit: `docs/reports/phase4_answer_quality_audit.md`
- Phase 4 report: `docs/reports/phase4_report.md`

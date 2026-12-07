# B4/B5 Model Evaluation and Selection

## B4 golden set

The JSONL golden set contains 39 cases: public evidence cases plus 4 edge/validator cases. It includes extraction, classification, generation, and validator prompt types and a JSON output schema for every case.

Files:

- `data/golden_set.jsonl`
- `data/prompt_registry.json`
- `phase4/evaluate_b4_b5.py`

## Required metrics

The harness reports:

- Schema validity first pass and after repair.
- Extraction exact match and field F1.
- Classification accuracy and macro-F1.
- Generation token F1.
- Validator rule-violation count.
- P50/P95 end-to-end latency.
- Input/output tokens.
- Hosted cost (0 USD for local Ollama).
- Per-case JSON and CSV results.

## B5 three-model strategy

The evaluated local models are:

- `gpt-oss:20b`
- `qwen2.5:7b-instruct`
- `deepseek-r1:7b`

The harness runs the full JSONL set where the local runtime completes all cases. Completed smoke artifacts do not justify model selection until the full 39-case run is available.

## Selection policy

Prefer model/use-case selection only if a model improves its task metric without reducing schema validity below 95%. A migration gate should require:

- Schema validity after repair >= 95%.
- Macro-F1 drop <= 2 percentage points for classification.
- Extraction field-F1 drop <= 2 percentage points.
- Generation token-F1 drop <= 2 percentage points.
- P95 end-to-end latency <= 90 seconds.
- No increase in validator rule violations.

## Deployment strategy

- Use shadow mode for 100% of new prompts for at least one evaluation batch.
- Canary 5% of live traffic; increase to 25%, then 100% only after gates pass.
- Roll back to the current model immediately on schema validity <95%, repeated output-rule violations, or P95 >90 seconds.
- Keep per-case traces and prompt/model versions for diagnosis.

## Honest status

No model-selection conclusion is valid until the full 39-case cross-model artifacts contain no generation errors. Smoke runs are recorded separately and must not be interpreted as full-set evidence.

# Phase 4 Answer Quality Audit

## Run audited

- Model: Qwen2.5:3b
- Prompt: `three_shot`
- Retrieval: `top_k=10`, archive mirror
- Cases: 35; all generations completed
- Token F1: 0.481122 overall, 0.524091 held out. This is lexical overlap, not semantic correctness.
- Citation validator: 31/35 passed; GS_PUB_004, GS_PUB_013, GS_PUB_017, and GS_PUB_030 had missing/invalid citations.

The manual verdicts below compare each answer with its question and golden reference. The citation validator checks whether cited source/page pairs occur in retrieved context; a `PASSED` result does not establish that the evidence supports the answer.

## Case-by-case manual review

| Case | Citation check | Manual verdict | Finding |
|---|---|---|---|
| GS_PUB_001 | PASSED | Correct | Covers the required offer-comparison fields and KFS link. |
| GS_PUB_002 | PASSED | Correct | Gives age, occupation, income, and audit retention. |
| GS_PUB_003 | PASSED | Correct | Identifies the KFS requirement. |
| GS_PUB_004 | MISSING_CITATION | Incorrect | Gives account/title-document steps, not delivery to the borrower's registered, verified email or SMS. |
| GS_PUB_005 | PASSED | Correct | Gives the seven-working-day deadline. |
| GS_PUB_006 | PASSED | Correct | States data must be on hardware located in India. |
| GS_PUB_007 | PASSED | Correct | Gives credit assessment/risk profiling and disclosure to prospective lenders. |
| GS_PUB_008 | PASSED | Correct | Correctly prohibits using one lender's funds to replace another's. |
| GS_PUB_009 | PASSED | Incorrect | Adds a percent sign: the leverage ratio limit is 2, not 2.0%. |
| GS_PUB_010 | PASSED | Partial | Gives the Rs. 50 lakh cap and net-worth condition, but omits the certificate requirement for lending above Rs. 10 lakh. |
| GS_PUB_011 | PASSED | Incorrect | Answers the lender's Rs. 50 lakh exposure cap instead of the borrower's Rs. 10 lakh aggregate cap. |
| GS_PUB_012 | PASSED | Incorrect | Substitutes the aggregate lender cap for the Rs. 50,000 same-lender/same-borrower limit. |
| GS_PUB_013 | MISSING_CITATION | Incorrect | Refuses; the reference states the maturity must not exceed 36 months. |
| GS_PUB_014 | PASSED | Correct | Gives the one-page KFS and key contents; the extra rejection detail is not needed. |
| GS_PUB_015 | PASSED | Correct | Gives the written-specific-reasons requirement. |
| GS_PUB_016 | PASSED | Partial | Gives the outstanding balance and excludes total amount due, but omits payment/refund/reversal adjustments. |
| GS_PUB_017 | MISSING_CITATION | Incorrect | Says no evidence was found; the expected response period is at least 21 days. |
| GS_PUB_018 | PASSED | Partial | States two factors, but omits the exemption qualification and cites a 2026 direction for a 2025 question. |
| GS_PUB_019 | PASSED | Partial | Says a factor must be dynamic but omits proof of possession unique to the transaction. |
| GS_PUB_020 | PASSED | Partial | Correctly states 30 days, but adds an unrequested LCR schedule and applicability claims. |
| GS_PUB_021 | PASSED | Incorrect | Gives 32% and associates it with foreign banks; the UCB target is 60%. |
| GS_PUB_022 | PASSED | Correct | Gives the 7.5% micro-enterprise sub-target. |
| GS_PUB_023 | PASSED | Correct | Gives the 12% weaker-sections target. |
| GS_PUB_024 | PASSED | Correct | Gives the scheduled 50% minimum LCR from December 1, 2021. |
| GS_PUB_025 | PASSED | Correct | Gives the scheduled 70% minimum LCR. |
| GS_PUB_026 | PASSED | Correct | Gives the scheduled 100% minimum LCR. |
| GS_PUB_027 | PASSED | Correct | Gives the 125% consumer-credit risk weight and exclusion scope. |
| GS_PUB_028 | PASSED | Correct | Gives the 125% credit-card-receivables risk weight. |
| GS_PUB_029 | PASSED | Correct | Gives the 100% education-loan risk weight. |
| GS_PUB_030 | MISSING_CITATION | Partial | Gives the 50% risk weight, but emits all ten evidence IDs in one malformed citation. |
| GS_PUB_031 | PASSED | Correct | Gives 0% for the specified B1 condition. |
| GS_PUB_032 | PASSED | Correct | Gives 100% for the specified B10 condition. |
| GS_PUB_033 | PASSED | Partial | Gives Rs. 5 lakh, but adds the contradictory phrase “above ₹100 crore and up to ₹100 crore.” |
| GS_PUB_034 | PASSED | Correct | Gives ₹2 lakh for the specified DTL/CRAR intersection. |
| GS_PUB_035 | PASSED | Correct | Gives the ₹1 crore premature-withdrawal threshold. |

Summary: 21 answers match the reference, 7 are partial/incomplete, and 7 are incorrect. This is a manual reference-based answer review; faithfulness to the retrieved evidence and repeatability are assessed separately.

## Known correction priorities

1. Improve retrieval/context selection for GS_PUB_004, GS_PUB_013, and GS_PUB_017; each returned the wrong content or refused despite the answer being in the corpus.
2. Resolve entity/limit confusion in GS_PUB_011 and GS_PUB_012, and preserve exact units in GS_PUB_009.
3. Tighten prompts for answer scope, exceptions, and citations; especially GS_PUB_018, GS_PUB_019, GS_PUB_030, and GS_PUB_033.
4. Do not treat the 31 citation-validator passes as 31 semantically supported answers.

## A4 evaluation rubric summary — 2.0/2.0 target

| Requirement | Evidence | Status |
|---|---|---|
| Golden-set quality: at least 30 questions | `data/golden_set.json`: 35 cases with source document, page, modality, and ground-truth answer | Complete |
| Retrieval and answer metrics | Recall@1/5/10, MRR, nDCG@10, token F1, citation validation, latency, repeatability | Complete |
| Automatic approach | Qwen2.5:7b-instruct evidence-faithfulness judge, temperature 0, with 35/35 judgments | Complete |
| Automatic-versus-golden agreement | 16/35 exact three-label agreement (45.7%) and disagreement analysis | Complete |
| Failure analysis: at least three cases | GS_PUB_013, GS_PUB_011, and GS_PUB_030 with cause and fix | Complete |
| Evidence honesty | Historical 3b runs are not mixed with live 7b results; limitations and NOT_RUN areas remain explicit | Complete |

The only rubric-related coverage gap is the absence of image cases and genuine image retrieval. The 35-question set is complete for text/table evidence and exceeds 30 questions, but its text/table/image spread is currently 20/15/0 rather than including image-based questions.

## E5 submission evidence summary

### Golden set and automatic approach

- Golden set: `data/golden_set.json` contains 35 hand-curated questions, 20 text and 15 table, each with an expected answer and source document/page.
- Retrieval hit: exact source document and page/slide match in the retrieved top-k.
- Automatic approach: a local Qwen2.5:7b-instruct LLM-as-judge assesses whether material answer claims are supported by retrieved context. It is independent of the golden reference for faithfulness, while token F1 and manual review remain correctness baselines.
- Evidence-based validation: the output guardrail checks that citations correspond to retrieved source/page pairs; it does not prove that the answer claims are supported, so judge labels and manual semantic review are also reported.

### Metric tables

| Retrieval split | Recall@1 | Recall@5 | Recall@10 | MRR | nDCG@10 | P50 ms | P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full, 35 | 0.400000 | 0.742857 | 0.885714 | 0.560306 | 0.638489 | 27.228 | 40.933 |
| Held-out, 11 | 0.363636 | 0.818182 | 1.000000 | 0.533333 | 0.643581 | 0.001 | 0.003 |

| Answer metric | Full, 35 | Held-out, 11 |
|---|---:|---:|
| Successful generations | 35 | 11 |
| Token-F1 mean | 0.542417 | 0.580170 |
| Valid citation cases | 26 | 9 |
| End-to-end P50 | 6.611 s | 6.467 s |
| End-to-end P95 | 8.632 s | 7.801 s |

### Agreement analysis

The live judge judged 35/35 answers: 25 SUPPORTED, 2 PARTIAL, 8 UNSUPPORTED. Comparing its three labels with the manual reference-based verdict found exact category agreement in 16/35 cases (45.7%). It agreed with 14 of 21 manual correct answers, but marked 5 manual-correct answers UNSUPPORTED and 5 manual-incorrect answers SUPPORTED. The judge agrees most reliably on clear support, but is not a semantic ground-truth substitute.

### Evidence-based failure table

| Case | Evidence/retrieval finding | Cause | Proposed fix |
|---|---|---|---|
| GS_PUB_013 | Gold page was outside the top-10 retrieval context and answer was a refusal. | Retrieval miss plus conservative refusal. | Query expansion for P2P maturity terms and an evidence-present answer rule. |
| GS_PUB_011 | Citation was valid, but the generator answered the lender's Rs. 50 lakh cap rather than the borrower's Rs. 10 lakh cap. | Adjacent entity/limit confusion. | Entity-aware answer verification and focused examples. |
| GS_PUB_030 | The answer emitted ten evidence IDs in one malformed citation. | Evidence-ID formatting failure. | Emit one canonical source/page citation and reject malformed lists. |

## Live rerun completed 2026-12-07

The local Ollama commands completed successfully after restoring dependencies. The latest run used `qwen2.5:7b-instruct`, not `qwen2.5:3b`, because that is the model name actually recorded in the generated manifests.

- Answer generation: 35/35 successful; top-k 10; `three_shot`; token F1 0.542417 overall and 0.580170 held out.
- Citation guardrail: 26/35 valid citation cases overall; 9/11 held out.
- Generation latency: P50 6.565 s, P95 8.563 s overall; end-to-end P50 6.611 s, P95 8.632 s overall.
- Smoke run: 1/1 successful; 0.542857 token F1 and a 7.922 s end-to-end P95 for the one case.
- Repeat and judge quality run: 35/35 repeated and 35/35 judged; exact answer match 100%, paired token F1 100%, and citation-set match 100%.
- Independent judge: `qwen2.5:7b-instruct` at temperature 0, labels: 25 SUPPORTED, 2 PARTIAL, 8 UNSUPPORTED. Fully supported rate: 71.43%.
- The repeat and judge are not semantic correctness by themselves. The judge is a local LLM estimate and should be manually reviewed.

Unsupported judge cases: GS_PUB_009, GS_PUB_013, GS_PUB_024, GS_PUB_025, GS_PUB_032, GS_PUB_033, GS_PUB_034, and GS_PUB_035.

Retrieval rerun evidence used for this audit: full Recall@10 0.885714 and held-out Recall@10 1.0. Full MRR was 0.560306. Phase 4 tests passed 27/27.

## A4 alternative-judge comparison

The rubric's hand-curated golden set has 35 cases, exceeding the 30-case minimum: 20 text and 15 table cases, with 0 image cases. The independent Qwen2.5:7b-instruct judge was therefore compared against the 35-case manual answer audit.

| Manual verdict | Judge SUPPORTED | Judge PARTIAL | Judge UNSUPPORTED |
|---|---:|---:|---:|
| Correct | 14 | 2 | 5 |
| Partial | 6 | 0 | 1 |
| Incorrect | 5 | 0 | 2 |

Using SUPPORTED/PARTIAL/UNSUPPORTED as three semantic buckets, exact agreement with the manual audit was 16/35 (45.7%). The judge agreed most often on obvious supported answers, but could not reliably distinguish partial/incorrect answers. It marked 5 correct answers as UNSUPPORTED and 5 incorrect answers as SUPPORTED. These discrepancies show that the judge is useful as an additional faithfulness signal, not a replacement for human/Reference-answer correctness grading. Its main limits are context-only judging, no guaranteed evidence grounding, and sensitivity to refusal/citation wording.

## A4 failure analysis

| Case | Observed cause | Proposed fix |
|---|---|---|
| GS_PUB_013 | The gold maturity answer was not in the top retrieved context and the generator refused despite relevant evidence; retrieval misses and conservative refusal interacted. | Improve source/page query expansion and add a prompt rule that answers a stated 36-month limit when the retrieved P2P passage contains it. |
| GS_PUB_011 | Adjacent lender and borrower caps were confused: the answer selected the lender's Rs. 50 lakh rule instead of the borrower's Rs. 10 lakh rule. | Add entity-aware extraction and verification that the answer subject exactly matches the question; include a focused example. |
| GS_PUB_030 | The answer combined ten evidence IDs into malformed citation text, preventing citation validation and obscuring the correct evidence. | Emit one canonical `[Source: ..., Page/Slide: ...]` per cited source/page and reject or normalize malformed ID lists before output. |

## Rubric gap: image questions

The active public golden set does not currently satisfy the requested text/table/image coverage. The parser emits no image elements and the PDF image objects are not extracted or classified. A separate image retrieval/OCR index and at least 10 hand-curated image questions are required before claiming this bullet as complete.

## Final top-10 rerun and repeat measurement

The answer-neutral query expansion and tightened citation/entity instructions were followed by a full 35-case Qwen2.5:3b run using `three_shot`, `top_k=10`, and temperature 0. The run completed all cases with token F1 **0.520857 overall** and **0.581251 held out**. Citation source/page validation passed for 29/35 cases; the broader output-guardrail pass count was 30/35 because a safe refusal can pass output validation without citing evidence.

A same-configuration repeat was completed for all 35 cases. Exact answer match was 31/35 (88.6%), mean paired token F1 was 0.977343, and citation-set match was 33/35 (94.3%). These are repeatability measures, not semantic correctness.

Spot-checks of the final answers confirm unresolved semantic/citation failures: GS_PUB_009 refuses despite the expected leverage ratio; GS_PUB_011 gives the wrong borrower cap; GS_PUB_012 and GS_PUB_013 do not answer; GS_PUB_017 refuses despite the response-period evidence; GS_PUB_021 confuses UCBs with foreign banks; and GS_PUB_028, GS_PUB_030, and GS_PUB_032 emit malformed evidence-ID lists. The citation validator does not catch all such issues.

The first faithfulness-judge attempt used DeepSeek-R1:7b but produced invalid labels or truncated responses for 29/35 cases. Its six valid `SUPPORTED` labels are insufficient for a full-set faithfulness claim. A Qwen3:4b judge-only rerun is in progress; report its metrics only after all 35 judgments complete.

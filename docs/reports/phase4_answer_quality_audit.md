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

## Final top-10 rerun and repeat measurement

The answer-neutral query expansion and tightened citation/entity instructions were followed by a full 35-case Qwen2.5:3b run using `three_shot`, `top_k=10`, and temperature 0. The run completed all cases with token F1 **0.520857 overall** and **0.581251 held out**. Citation source/page validation passed for 29/35 cases; the broader output-guardrail pass count was 30/35 because a safe refusal can pass output validation without citing evidence.

A same-configuration repeat was completed for all 35 cases. Exact answer match was 31/35 (88.6%), mean paired token F1 was 0.977343, and citation-set match was 33/35 (94.3%). These are repeatability measures, not semantic correctness.

Spot-checks of the final answers confirm unresolved semantic/citation failures: GS_PUB_009 refuses despite the expected leverage ratio; GS_PUB_011 gives the wrong borrower cap; GS_PUB_012 and GS_PUB_013 do not answer; GS_PUB_017 refuses despite the response-period evidence; GS_PUB_021 confuses UCBs with foreign banks; and GS_PUB_028, GS_PUB_030, and GS_PUB_032 emit malformed evidence-ID lists. The citation validator does not catch all such issues.

The first faithfulness-judge attempt used DeepSeek-R1:7b but produced invalid labels or truncated responses for 29/35 cases. Its six valid `SUPPORTED` labels are insufficient for a full-set faithfulness claim. A Qwen3:4b judge-only rerun is in progress; report its metrics only after all 35 judgments complete.

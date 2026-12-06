# Phase 4 Answer-Generation Failure Analysis

## Scope and baseline

This analysis covers the 14 cases that did not produce both a valid citation and a substantive answer in the Qwen2.5:3b run at `top_k=5`. The run completed all 35 cases. Its token F1 was 0.409687 overall and 0.373972 on the held-out split; token F1 is lexical overlap, not semantic grading. Eight cases were safe refusals and six had invalid citations.

Gold-page ranks below are from the same `archive-mirror` retrieval configuration, before answer generation. “Not in top 10” means the expected source/page pair was not present in the first ten retrieved results. A correct gold page in retrieval does not by itself prove the model used the relevant passage.

## Case-level findings

| Case | Output status | Gold-page rank | Observed failure and likely cause |
|---|---|---:|---|
| GS_PUB_003 | Safe refusal | 8 | Relevant evidence fell outside the five passages sent to the model. |
| GS_PUB_004 | Invalid citation | Not in top 10 | The answer described unrelated digital-lending/P2P provisions and cited retrieved pages that do not support the requested rule. This is a retrieval miss, not just a citation-format issue. |
| GS_PUB_005 | Invalid citation | 1 | The answer substantially matched the reference, but the model altered/truncated the long source filename, so exact source validation failed. |
| GS_PUB_007 | Invalid citation | 5 | The answer was substantially relevant, but the model omitted `.pdf` from the source name. |
| GS_PUB_008 | Safe refusal | 4 | The retrieved passage explicitly prohibits using one lender's funds to repay another lender's loan; the model refused despite the evidence being present. |
| GS_PUB_011 | Invalid citation | 2 | The model answered with the lender's aggregate exposure cap (Rs. 50 lakh) instead of the borrower's aggregate loan limit (Rs. 10 lakh), confusing adjacent rules and citing the wrong provision. |
| GS_PUB_013 | Safe refusal | 10 | The expected page was retrieved only at rank 10 and was absent from the model's top-five context. |
| GS_PUB_016 | Safe refusal | 3 | The retrieved page contains the outstanding-balance rule for calculating late fees, but the model refused. |
| GS_PUB_019 | Invalid citation | 2 | Relevant evidence was retrieved, but the model cited page 5, which was not among the retrieved results, instead of the expected page 4; the answer also omitted part of the rule's transaction-specific condition. |
| GS_PUB_023 | Safe refusal | 1 | The retrieved table contains “Advances to Weaker Sections — 12%”; the model failed to answer from the table. |
| GS_PUB_024 | Safe refusal | 6 | The expected page was outside the top-five context, though present at rank 6. |
| GS_PUB_027 | Safe refusal | Not in top 10 | The expected evidence was not retrieved, consistent with a source/version or retrieval coverage gap. |
| GS_PUB_028 | Invalid citation | 8 | The answer gave 125%, but cited an unrelated 2025 direction/page 15 rather than the expected 2024 source/page 42, retrieved at rank 8. |
| GS_PUB_034 | Safe refusal | 1 | The retrieved table contains the requested CRAR/DTL condition and ₹2 lakh value; the model did not combine the table conditions and refused. |

## Root-cause summary and follow-up

1. **Retrieval/context coverage:** Four expected pages were ranks 6–10 and would enter the context with `top_k=10`; two were still absent at rank 10. Raising `top_k` alone therefore cannot fix all retrieval misses and may increase prompt cost. Measure the targeted cases at `top_k=10`, then address the remaining misses through query/evidence selection rather than assuming more context is always better.
2. **Evidence interpretation:** Four refusals occurred despite directly relevant evidence in the top five, including two table cases. The prompt should instruct the model to answer when evidence is present and emphasize table-row/condition matching. This is a hypothesis to test, not a proven prompt-only cause.
3. **Citation reliability:** Long filenames are easy for the model to corrupt, and the model sometimes cites pages it did not receive. Compact evidence IDs can remove filename transcription errors by expanding a selected ID deterministically to its retrieved source/page. This does not establish semantic support: selecting the wrong evidence ID can still produce a validly formatted but incorrect citation.
4. **Adjacent-rule confusion:** GS_PUB_011 demonstrates that a validly cited nearby passage can still answer the wrong entity/limit. The answer must be checked against the exact subject and condition in the question, not only for citation presence.

## Top-10 follow-up result

The 14-case follow-up completed with no generation errors, using Qwen2.5:3b, `top_k=10`, and `evidence_id_expansion_v1`. Completion is not answer success:

- 12/14 outputs were `SAFE_REFUSAL`.
- GS_PUB_013 produced a relevant 36-month answer but no citation (`MISSING_CITATION`).
- GS_PUB_034 produced only a canonical citation to page 8, without an answer; its citation validator status was `PASSED`.
- Therefore, **0/14 outputs contained both a substantive answer and a valid citation**.
- The subset's token F1 was 0.046381 overall and 0.030526 on its five held-out cases. These are partial-subset lexical-overlap scores, not comparable full-set scores.
- Mean prompt size was 2,270.64 tokens. The reported output-guardrail pass rate of 92.9% counts safe refusals as passes; it must not be presented as answer success or citation accuracy.

Increasing `top_k` and switching to evidence IDs under the Jinja prompt did not resolve the failures. Do not run another full 35-case evaluation yet. The later three-shot smoke and normalized-table result are summarized below; use the 14-case subset to check whether those changes help beyond the two successful table cases before considering a full rerun.

## Table-context follow-up

The three-shot smoke run answered GS_PUB_023 correctly (12% for Advances to Weaker Sections) with a valid citation. GS_PUB_034 initially selected an adjacent ₹1 lakh cell instead of ₹2 lakh. The retrieved Markdown table had wrapped multi-line headers, so table context is now normalized into explicit row-to-column/value pairs. After that change, a targeted GS_PUB_034 run returned ₹2.00 lakh for the requested DTL/CRAR conditions and passed source/page citation validation (token F1 0.8). The focused test suite passed 18 tests.

This is a one-case validation, not evidence that the full failure set is fixed. The subsequent three-shot, `top_k=10` rerun of all 14 affected cases is summarized below.

## Three-shot top-10 rerun

The 14 affected cases were rerun with the three-shot prompt and normalized table context. All 14 generations completed. The partial-set token F1 was 0.505600 overall and 0.487669 on its five held-out cases. Citation validation passed for 12/14, with GS_PUB_004 missing a citation and GS_PUB_013 refusing.

Manual comparison with the golden references found remaining correctness issues that the citation validator does not detect:

- GS_PUB_004 answered with unrelated loan-account/title-document steps instead of explaining that signed loan documents must be sent to the borrower's registered and verified email or SMS.
- GS_PUB_011 again confused the borrower's Rs. 10 lakh aggregate cap with the lender's Rs. 50 lakh exposure cap, despite a citation that passed source/page validation.
- GS_PUB_013 refused despite the expected 36-month limit.
- GS_PUB_019 omitted the requirement that the dynamic/non-replicable factor be proven with possession unique to the transaction.
- GS_PUB_016 omitted the stated adjustments for payments, refunds, and reversed transactions.

The run materially improves the targeted subset and fixes the GS_PUB_034 table-cell answer, but it does not establish semantic correctness for all 14 cases. A full 35-case run at this configuration is now useful for complete measurement; report the known failures and do not treat citation-validation passes as correctness.

## Final answer-neutral query-expansion run

The preceding recommendation to defer another full run is superseded: a 35-case rerun completed with `three_shot`, `top_k=10`, and answer-neutral query expansion. It achieved token F1 0.520857 overall / 0.581251 held out, with valid source/page citations in 29/35 cases. The 14-case query-expansion subset measured 0.532890 overall / 0.585676 held out. These token-F1 values remain lexical-overlap metrics.

The latest run corrected GS_PUB_004's answer and improved several table answers, but did not resolve the main failure modes. GS_PUB_009, GS_PUB_011, GS_PUB_012, GS_PUB_013, GS_PUB_017, and GS_PUB_021 still have wrong, missing, or refused answers; GS_PUB_028, GS_PUB_030, and GS_PUB_032 still have malformed evidence-ID lists. The complete answer audit and repeat-consistency results are in `phase4_answer_quality_audit.md`.

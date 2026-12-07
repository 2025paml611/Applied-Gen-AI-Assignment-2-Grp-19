# Annotated Phase 4 Failure Cases

## GS_PUB_013 — retrieval miss and conservative refusal

- **Question:** What is the maximum maturity period for P2P loans?
- **Gold answer:** The maturity must not exceed 36 months.
- **Gold source/page:** P2P Master Direction, page 6.
- **Observed retrieval:** Expected page was absent from the top-10 result in the baseline run.
- **Observed answer:** “Insufficient evidence in provided documents.”
- **Root cause:** Retrieval coverage miss combined with a conservative refusal prompt.
- **Fix:** Add P2P maturity/query expansion and answer when evidence is present.
- **Retest state:** Live answer run still listed the case as UNSUPPORTED by the judge; remains a failed/open case.

## GS_PUB_011 — entity/limit confusion

- **Question:** What is the maximum aggregate amount a borrower may owe across P2P platforms?
- **Gold answer:** Rs. 10,00,000.
- **Gold source/page:** P2P Master Direction, page 6.
- **Retrieved evidence:** A valid P2P passage containing adjacent lender and borrower limits.
- **Observed answer:** Rs. 50,00,000, the lender aggregate limit.
- **Root cause:** Nearby-rule confusion; the subject entity was not verified against the question.
- **Fix:** Entity-aware post-generation validation and a focused prompt example distinguishing borrower/lender limits.
- **Retest state:** Live answer output is semantically incorrect despite citation-format validation.

## GS_PUB_030 — malformed multi-ID citation

- **Question:** Which risk weight applies under the stated capital-adequacy condition?
- **Gold/evidence context:** A 50%/other risk-weight table.
- **Observed answer:** The 50% value with ten evidence IDs in one malformed citation.
- **Root cause:** Evidence-ID formatting and citation expansion failure.
- **Fix:** Emit at most the smallest set of canonical `[Source: ..., Page/Slide: ...]` citations and validate before output.
- **Retest state:** Live judge marked the case SUPPORTED in some run data, but malformed citation behavior remains a formatting/grounding risk and must not be counted solely by token F1.

## GS_PUB_028 — edition/source ambiguity

- **Question:** Which risk weight applies to credit-card receivables?
- **Gold source/page:** 2024 local-area-banks capital-adquacy source, page 42.
- **Observed retrieval:** Retrieved related but edition/subject-adjacent passages.
- **Root cause:** Same-topic documents and updated editions compete in ranking.
- **Fix:** Use publication identifier/version filters, source-revision metadata, and negative ranking for newer unrelated directions.

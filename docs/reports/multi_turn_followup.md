# Annotated Multi-Turn Follow-Up Evidence

## Transcript

**Turn 1 — User:** What is the maximum aggregate amount a borrower may owe across P2P platforms at one time?

**System:** Retrieved the P2P Master Direction passages. Memory state: no prior turn.

**Turn 1 answer:** “Rs. 10,00,000 at any point in time across all P2P platforms.”

**Retrieved evidence:** GS_PUB_011 gold source/page: P2P Master Direction, page 6.

**Turn 2 — User:** What is the limit for one lender to the same borrower across those platforms?

**System:** Follow-up resolved through memory. The pronouns and “those platforms” were expanded to P2P platforms and the prior borrower-context was changed to a lender/same-borrower relation.

**Turn 2 answer:** “Rs. 50,000 for one lender's exposure to the same borrower across all P2P platforms.”

**Retrieved evidence:** GS_PUB_012 gold source/page: P2P Master Direction, page 6.

## Annotation

| Turn | Query expansion | Retrieved evidence | Correctness | Observed risk |
|---|---|---|---|---|
| 1 | No prior context | Borrower aggregate cap on page 6 | Correct entity and unit | Adjacent lender cap can confuse entity |
| 2 | “those platforms” resolved to P2P platforms; subject changed to lender | Same-borrower exposure page 6 | Correct entity and unit | Memory may incorrectly carry the prior Rs. 10 lakh value |

## Failure guard

A follow-up must not inherit the prior numeric subject. The prompt and post-answer verifier should check that the answer entity matches the current question: borrower aggregate, lender aggregate, or lender/same-borrower exposure.

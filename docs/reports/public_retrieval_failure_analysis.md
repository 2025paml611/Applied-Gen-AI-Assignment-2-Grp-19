# Public Retrieval Failure Analysis

## Scope and result

This analysis uses the public-corpus run in `artifacts/benchmarks/current/phase4_public_golden/`. Five of 35 full-set cases missed their expected source page under the benchmark's exact `doc_name + page_or_slide` hit definition: `GS_PUB_003`, `GS_PUB_004`, `GS_PUB_013`, `GS_PUB_027`, and `GS_PUB_028`. `GS_PUB_004` is also the single held-out miss.

The expected evidence was checked against the declared page and modality in `data/parsed_elements.json`. Causes below are interpretations of the recorded rankings and source evidence, not proof from a component-level ablation. No golden questions or benchmark scores were changed during this analysis. The run is retrieval-only; it does not establish whether an LLM would have answered correctly from the returned context.

## Annotated failures

### GS_PUB_003 — Digital Lending borrower disclosure

- **Expected evidence:** Digital Lending Directions, page 8, text. The page is headed “Disclosures to borrowers” and says the regulated entity must provide a Key Fact Statement (KFS).
- **Observed ranking:** Page 8 is absent from the top 10. The same document's Annex I on page 21 ranks first, with pages 4 and 3 also ahead of the target.
- **Likely cause:** The query asks broadly about a “disclosure” to a “borrower.” Those terms occur in multiple sections, so page-level lexical ranking favors other disclosure-related passages over the specific borrower-disclosure section.
- **Proposed fix:** Index paragraph/section text with its heading and surrounding context rather than relying only on the current page-level representation. Add a section-aware reranker or phrase weighting for the question's intent, then retest against all 35 cases and the held-out split.

### GS_PUB_004 — Delivery of signed loan documents

- **Expected evidence:** Digital Lending Directions, page 8, text. Paragraph 8(iii) requires digitally signed documents to flow automatically to the borrower's registered and verified email/SMS upon execution.
- **Observed ranking:** The expected page is absent from the top 10. A cyber-resilience direction for non-bank payment system operators ranks first; the target document's page 4 ranks second.
- **Likely cause:** Terms such as “signed,” “documents,” and “transaction” are not sufficiently discriminative in the current page-level ranking. The most relevant wording—automatic delivery to a registered email/SMS after execution—is not reflected strongly in the query.
- **Proposed fix:** Improve phrase- and section-aware ranking for delivery-channel and timing language, and evaluate a semantic reranker against the lexical baseline. Keep the original question unchanged for the regression run to avoid tuning the benchmark item itself.

### GS_PUB_013 — NBFC-P2P loan maturity

- **Expected evidence:** NBFC-P2P Directions, page 6, text. Paragraph 7(5) states that loan maturity must not exceed 36 months.
- **Observed ranking:** The target page is absent from the top 10. Other pages of the same P2P direction (including page 12) and a related amendment are ranked first.
- **Likely cause:** Document retrieval is successful, but ranking among pages of the correct document is not. The maturity limit appears among several prudential provisions on page 6, while the current index scores other P2P pages higher.
- **Proposed fix:** Use section-level chunks and rank constraints/limits with their paragraph headings; test query expansion for equivalent limit phrasing and a semantic reranker. Require the exact page to enter the top 10 without reducing held-out performance.

### GS_PUB_027 — Consumer-credit risk weight

- **Expected evidence:** Local Area Banks Capital Adequacy Directions (2021, updated 2024), page 42, table. Row 15 assigns a 125% risk weight to consumer credit, subject to the listed exclusions.
- **Observed ranking:** The top three results are pages 37, 33, and 39 of a related 2025 Local Area Banks capital-adequacy direction. The expected 2021-edition page 42 is absent from the top 10; page 16 of the expected document appears at rank 4.
- **Likely cause:** Two closely related editions compete for similar regulatory terms. Retrieval favors the newer edition, while the benchmark requires the specific cited edition and page. Whether the newer version contains equivalent rules has not been established here.
- **Proposed fix:** Add publication/version metadata to document and page ranking. Manually compare the two editions before treating either as an alternate relevant source; do not broaden the gold relevance set solely to improve the score.

### GS_PUB_028 — Credit-card receivables risk weight

- **Expected evidence:** The same 2021/2024 Local Area Banks direction, page 42, table. Row 16 assigns a 125% risk weight to credit-card receivables.
- **Observed ranking:** Page 16 of the expected document ranks first, but it is a text passage listing an earlier circular on risk weights for consumer credit “except credit card receivables”; the expected table page is absent from the top 10. Pages from the related 2025 edition also rank highly.
- **Likely cause:** The correct document is retrieved, but a non-answer passage with overlapping terminology outranks the actual table. The close 2025 edition adds a second source of competition.
- **Proposed fix:** Improve table-row representation and table-aware reranking, while applying edition-aware ranking. Confirm the retrieved table contains both the requested item and value before counting it as evidence.

## Follow-up verification

These are proposed fixes, not completed changes. Preserve this run as the untuned baseline. For any future retrieval change, rerun the same public golden set and report full and held-out Recall@10, MRR, modality breakdowns, and per-case ranks. A fix should not be accepted solely because these five cases improve; it must not materially regress the remaining cases or held-out results.

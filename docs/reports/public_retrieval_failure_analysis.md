# Public Retrieval Failure Analysis

## Scope and result

The preserved untuned baseline is `artifacts/benchmarks/current/phase4_public_golden/`. Five of 35 cases missed their expected page under the exact `doc_name + page_or_slide` hit definition: `GS_PUB_003`, `GS_PUB_004`, `GS_PUB_013`, `GS_PUB_027`, and `GS_PUB_028`; `GS_PUB_004` is also the held-out miss.

A follow-up run on the unchanged golden set is saved in `artifacts/benchmarks/current/phase4_public_golden_table_intent/`. The retriever now downweights table elements when the query lacks its existing table-intent terms. Full Recall@10 rose from 0.857 to 0.943 and MRR from 0.565 to 0.610; held-out Recall@10 stayed at 0.909 and MRR rose from 0.523 to 0.583. `GS_PUB_003` (rank 8), `GS_PUB_013` (rank 10), and `GS_PUB_028` (rank 8) now enter the top 10. `GS_PUB_004` and `GS_PUB_027` remain misses. These are retrieval-only measurements, not evidence of answer correctness.

By modality, full-set Recall@10 rose from 0.850 to 0.950 for text and from 0.867 to 0.933 for tables; held-out Recall@10 remained 0.833 for text and 1.000 for tables.

The expected evidence was checked against the declared page and modality in `data/parsed_elements.json`. Causes below are interpretations of the recorded rankings and source evidence, not proof from a component-level ablation. No golden questions or benchmark scores were changed during this analysis. The run is retrieval-only; it does not establish whether an LLM would have answered correctly from the returned context.

## Annotated failures

### GS_PUB_003 — Digital Lending borrower disclosure

- **Expected evidence:** Digital Lending Directions, page 8, text. The page is headed “Disclosures to borrowers” and says the regulated entity must provide a Key Fact Statement (KFS).
- **Untuned baseline:** Page 8 is absent from the top 10. The same document's Annex I on page 21 ranks first, with pages 4 and 3 also ahead of the target.
- **Follow-up:** Page 8 is retrieved at rank 8 after table downweighting for queries without table-intent terms.
- **Likely cause:** The query asks broadly about a “disclosure” to a “borrower.” Those terms occur in multiple sections, so page-level lexical ranking favors other disclosure-related passages over the specific borrower-disclosure section.
- **Remaining work:** Section-aware indexing or phrase weighting may improve the still-low rank; the follow-up does not establish the cause by itself.

### GS_PUB_004 — Delivery of signed loan documents

- **Expected evidence:** Digital Lending Directions, page 8, text. Paragraph 8(iii) requires digitally signed documents to flow automatically to the borrower's registered and verified email/SMS upon execution.
- **Observed ranking:** The expected page remains absent from the top 10. The target document's page 4 ranks first in the follow-up, while related P2P and HFC pages also appear.
- **Likely cause:** Terms such as “signed,” “documents,” and “transaction” are not sufficiently discriminative in the current page-level ranking. The most relevant wording—automatic delivery to a registered email/SMS after execution—is not reflected strongly in the query.
- **Proposed fix:** Improve phrase- and section-aware ranking for delivery-channel and timing language, and evaluate a semantic reranker against the lexical baseline. Keep the original question unchanged for regression runs.

### GS_PUB_013 — NBFC-P2P loan maturity

- **Expected evidence:** NBFC-P2P Directions, page 6, text. Paragraph 7(5) states that loan maturity must not exceed 36 months.
- **Untuned baseline:** The target page is absent from the top 10; other pages of the same P2P direction (including page 12) and a related amendment rank first.
- **Follow-up:** The expected page enters at rank 10.
- **Likely cause:** Document retrieval is successful, but ranking among pages of the correct document is not. The maturity limit appears among several prudential provisions on page 6, while the current index scores other P2P pages higher.
- **Remaining work:** Improve the low rank with section-level context or equivalent-limit phrasing; keep checking held-out performance.

### GS_PUB_027 — Consumer-credit risk weight

- **Expected evidence:** Local Area Banks Capital Adequacy Directions (2021, updated 2024), page 42, table. Row 15 assigns a 125% risk weight to consumer credit, subject to the listed exclusions.
- **Observed ranking:** The top three results remain pages 37, 33, and 39 of a related 2025 Local Area Banks capital-adequacy direction. The expected 2021-edition page 42 is absent from the top 10; page 16 of the expected document appears at rank 4.
- **Likely cause:** Two closely related editions compete for similar regulatory terms. Retrieval favors the newer edition, while the benchmark requires the specific cited edition and page. Whether the newer version contains equivalent rules has not been established here.
- **Proposed fix:** Add publication/version metadata to document and page ranking. Manually compare the two editions before treating either as an alternate relevant source; do not broaden the gold relevance set solely to improve the score.

### GS_PUB_028 — Credit-card receivables risk weight

- **Expected evidence:** The same 2021/2024 Local Area Banks direction, page 42, table. Row 16 assigns a 125% risk weight to credit-card receivables.
- **Untuned baseline:** Page 16 of the expected document ranks first, but it is a text passage listing an earlier circular on risk weights for consumer credit “except credit card receivables”; the expected table page is absent from the top 10. Pages from the related 2025 edition also rank highly.
- **Follow-up:** The expected page enters at rank 8, while page 16 remains the top result.
- **Likely cause:** The correct document is retrieved, but a non-answer passage with overlapping terminology outranks the actual table. The close 2025 edition adds a second source of competition.
- **Proposed fix:** Improve table-row representation and table-aware reranking, while applying edition-aware ranking. Confirm the retrieved table contains both the requested item and value before counting it as evidence.

## Follow-up verification

The table downweighting is the only change measured so far; it partially improves the five original misses but does not resolve the edition ambiguity or the signed-document delivery case. Preserve the untuned run as the baseline. For future changes, rerun the same public golden set and report full and held-out Recall@10, MRR, modality breakdowns, and per-case ranks. Do not accept a fix solely because these five cases improve; check the remaining cases and held-out results too.

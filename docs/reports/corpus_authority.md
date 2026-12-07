# Authoritative Corpus Evidence

## Counts

| Measure | Count |
|---|---:|
| Unique byte-distinct document contents | 288 |
| Public archive-mirror documents | 119 |
| Locally generated/supplemental documents | 169 |
| PDF documents | 169 |
| PPTX documents | 119 |
| Parsed elements | 7788 |
| Text elements | 5420 |
| Table elements | 2368 |
| Parser-emitted image elements | 0 |
| Public archive-mirror PDF pages | 4912 |
| Full-union PDF pages | 4962 |
| Generated PPTX slides | 458 |

## Preprocessing and exclusions

- The inventory is deduplicated by SHA-256 document content.
- Public archive-mirror files are the authoritative rubric-counted corpus.
- Locally generated files are supplemental and excluded from primary public metrics.
- PDFs use pdfplumber text/table extraction, with pypdf in-memory stream repair for recoverable corrupt PDFs.
- PPTX files use python-pptx text/table extraction.
- Embedded or visual image objects are not extracted, classified, OCRed, or indexed as image elements.

## Reporting rule

Do not combine the 119 public archive-mirror files with the 169 generated files when reporting the public corpus. Use this artifact and `data/corpus_inventory.json` as authority.

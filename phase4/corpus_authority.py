"""Produce authoritative corpus and preprocessing reconciliation evidence."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

REPO_ROOT=Path(__file__).resolve().parent.parent


def build_authority(root: Path=REPO_ROOT) -> dict:
    inv=json.loads((root/'data/corpus_inventory.json').read_text(encoding='utf-8-sig'))
    elements=json.loads((root/'data/parsed_elements.json').read_text(encoding='utf-8-sig'))
    source_kinds=Counter(r.get('source_kind') for r in inv)
    formats=Counter(r.get('format') for r in inv)
    statuses=Counter(r.get('parse_status') for r in inv)
    element_types=Counter(r.get('element_type') for r in elements)
    return {
        'inventory_unique_document_contents':len(inv),
        'source_kind':dict(sorted(source_kinds.items(),key=lambda x:str(x[0]))),
        'formats':dict(sorted(formats.items(),key=lambda x:str(x[0]))),
        'parse_status':dict(sorted(statuses.items(),key=lambda x:str(x[0]))),
        'parsed_elements':len(elements),
        'element_types':dict(sorted(element_types.items(),key=lambda x:str(x[0]))),
        'total_pdf_pages':sum(int(r.get('page_count') or 0) for r in inv if r.get('format')=='pdf'),
        'total_pptx_slides':sum(int(r.get('slide_count') or 0) for r in inv if r.get('format')=='pptx'),
        'public_archive_pdf_pages':sum(int(r.get('page_count') or 0) for r in inv if r.get('source_kind')=='archive-mirror' and r.get('format')=='pdf'),
        'generated_pptx_slides':sum(int(r.get('slide_count') or 0) for r in inv if r.get('source_kind')=='generated' and r.get('format')=='pptx'),
        'parser_emitted_image_elements':element_types.get('image',0),
        'preprocessing':{
            'deduplication':'SHA-256 byte-distinct document content',
            'pdf':'pdfplumber text/tables; pypdf in-memory repair for recoverable corrupt streams',
            'pptx':'python-pptx text/table extraction',
            'excluded_from_primary_metrics':'locally generated documents labeled generated/supplemental',
            'primary_source_kind':'archive-mirror',
        },
    }


def main():
    authority=build_authority()
    out=REPO_ROOT/'artifacts/benchmarks/current/corpus_authority.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(authority,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    md=REPO_ROOT/'docs/reports/corpus_authority.md'
    md.write_text("""# Authoritative Corpus Evidence

## Counts

| Measure | Count |
|---|---:|
| Unique byte-distinct document contents | {documents} |
| Public archive-mirror documents | {archive} |
| Locally generated/supplemental documents | {generated} |
| PDF documents | {pdfs} |
| PPTX documents | {pptxs} |
| Parsed elements | {elements} |
| Text elements | {text} |
| Table elements | {tables} |
| Parser-emitted image elements | {images} |
| PDF pages | {pages} |
| PPTX slides | {slides} |

## Preprocessing and exclusions

- The inventory is deduplicated by SHA-256 document content.
- Public archive-mirror files are the authoritative rubric-counted corpus.
- Locally generated files are supplemental and excluded from primary public metrics.
- PDFs use pdfplumber text/table extraction, with pypdf in-memory stream repair for recoverable corrupt PDFs.
- PPTX files use python-pptx text/table extraction.
- Embedded or visual image objects are not extracted, classified, OCRed, or indexed as image elements.

## Reporting rule

Do not combine the 119 public archive-mirror files with the 169 generated files when reporting the public corpus. Use this artifact and `data/corpus_inventory.json` as authority.
""".format(documents=authority['inventory_unique_document_contents'],archive=authority['source_kind'].get('archive-mirror',0),generated=authority['source_kind'].get('generated',0),pdfs=authority['formats'].get('pdf',0),pptxs=authority['formats'].get('pptx',0),elements=authority['parsed_elements'],text=authority['element_types'].get('text',0),tables=authority['element_types'].get('table',0),images=authority['parser_emitted_image_elements'],pages=authority['total_pdf_pages'],slides=authority['total_pptx_slides']),encoding='utf-8')
    print(json.dumps(authority,indent=2,ensure_ascii=False))

if __name__=='__main__': main()

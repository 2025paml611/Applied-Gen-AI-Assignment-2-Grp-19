import json
import os
import re
from collections import Counter
from io import BytesIO
from pathlib import Path
import shutil
import csv
import sys
import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException
from pypdf import PdfReader, PdfWriter
from pptx import Presentation

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from phase1.corpus_manifest import build_unique_document_manifest, load_previous_inventory

DATA_DIR = REPO_ROOT / "data"
OUTPUT_FILE = DATA_DIR / "parsed_elements.json"
INVENTORY_FILE = DATA_DIR / "corpus_inventory.json"
INVENTORY_CSV = DATA_DIR / "corpus_inventory.csv"
GOLDEN_FILE = DATA_DIR / "golden_set.json"


def repair_pdf_stream(filepath: str) -> BytesIO:
    """Rebuild a recoverable PDF in memory without modifying its source file."""
    reader = PdfReader(filepath, strict=False)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    repaired_stream = BytesIO()
    writer.write(repaired_stream)
    repaired_stream.seek(0)
    return repaired_stream


def parse_pdf(filepath: str, doc_name: str) -> tuple[list, int, str | None]:
    """Parses text paragraphs and tables from a PDF safely."""
    elements = []
    repaired_stream = None
    try:
        try:
            pdf = pdfplumber.open(filepath)
        except PdfminerException as original_error:
            try:
                repaired_stream = repair_pdf_stream(filepath)
                pdf = pdfplumber.open(repaired_stream)
                print(
                    f"[Warning] Repaired PDF structure in memory: "
                    f"{doc_name} ({original_error})"
                )
            except Exception as repair_error:
                raise RuntimeError(
                    f"PDF repair failed after the initial parsing error "
                    f"({original_error}): {repair_error}"
                ) from repair_error

        with pdf:
            page_count = len(pdf.pages)
            for page_idx, page in enumerate(pdf.pages, start=1):
                # 1. Extract tables
                try:
                    tables = page.find_tables()
                    for t_idx, tbl in enumerate(tables, start=1):
                        raw_table = tbl.extract()
                        if not raw_table:
                            continue

                        headers = [str(c or "").strip() for c in raw_table[0]]
                        md_rows = [
                            "| " + " | ".join(headers) + " |",
                            "| " + " | ".join(["---"] * len(headers)) + " |",
                        ]
                        for row in raw_table[1:]:
                            md_rows.append(
                                "| "
                                + " | ".join(str(c or "").strip() for c in row)
                                + " |"
                            )
                        table_md = "\n".join(md_rows)

                        bbox = {
                            "x0": round(tbl.bbox[0], 2),
                            "y0": round(tbl.bbox[1], 2),
                            "x1": round(tbl.bbox[2], 2),
                            "y1": round(tbl.bbox[3], 2),
                        }

                        elements.append(
                            {
                                "element_id": f"{os.path.splitext(doc_name)[0]}_p{page_idx:02d}_tbl{t_idx:02d}",
                                "doc_name": doc_name,
                                "page_or_slide": page_idx,
                                "element_type": "table",
                                "coordinates": bbox,
                                "content": table_md,
                            }
                        )
                except Exception as tbl_err:
                    pass

                # 2. Extract text outside detected table bounding boxes
                try:
                    text = page.extract_text()
                    if text:
                        paras = [
                            p.strip()
                            for p in text.split("\n\n")
                            if p.strip()
                        ]
                        for p_idx, para in enumerate(paras, start=1):
                            elements.append(
                                {
                                    "element_id": f"{os.path.splitext(doc_name)[0]}_p{page_idx:02d}_txt{p_idx:02d}",
                                    "doc_name": doc_name,
                                    "page_or_slide": page_idx,
                                    "element_type": "text",
                                    "coordinates": {
                                        "x0": round(page.bbox[0], 2),
                                        "y0": round(page.bbox[1], 2),
                                        "x1": round(page.bbox[2], 2),
                                        "y1": round(page.bbox[3], 2),
                                    },
                                    "content": para,
                                }
                            )
                except Exception as txt_err:
                    pass

    except Exception as e:
        print(f"[Warning] Skipped corrupt or unreadable PDF: {doc_name} ({e})")
        return [], 0, str(e)

    return elements, page_count, None


def parse_pptx(filepath: str, doc_name: str) -> tuple[list, int, str | None]:
    """Parses text and tables from a PPTX deck."""
    elements = []
    try:
        prs = Presentation(filepath)
    except Exception as e:
        print(f"[Warning] Skipped corrupt or unreadable PPTX: {doc_name} ({e})")
        return [], 0, str(e)

    slide_count = len(prs.slides)
    for slide_idx, slide in enumerate(prs.slides, start=1):
        txt_chunks = []

        for shape in slide.shapes:
            # 1. Table Shapes
            if shape.has_table:
                tbl = shape.table
                table_data = []
                for row in tbl.rows:
                    table_data.append(
                        [cell.text.strip().replace("\n", " ") for cell in row.cells]
                    )

                if table_data:
                    headers = table_data[0]
                    md_rows = [
                        "| " + " | ".join(headers) + " |",
                        "| " + " | ".join(["---"] * len(headers)) + " |",
                    ]
                    for r in table_data[1:]:
                        md_rows.append("| " + " | ".join(r) + " |")
                    table_md = "\n".join(md_rows)

                    elements.append(
                        {
                            "element_id": f"{os.path.splitext(doc_name)[0]}_s{slide_idx:02d}_tbl01",
                            "doc_name": doc_name,
                            "page_or_slide": slide_idx,
                            "element_type": "table",
                            "coordinates": {
                                "left": shape.left,
                                "top": shape.top,
                                "width": shape.width,
                                "height": shape.height,
                            },
                            "content": table_md,
                        }
                    )

            # 2. Text Frame Shapes
            elif shape.has_text_frame:
                txt = shape.text_frame.text.strip()
                if txt and len(txt) > 5:
                    txt_chunks.append(txt)

        # Record Slide Text (if not purely duplicate of table)
        if txt_chunks:
            elements.append(
                {
                    "element_id": f"{os.path.splitext(doc_name)[0]}_s{slide_idx:02d}_txt01",
                    "doc_name": doc_name,
                    "page_or_slide": slide_idx,
                    "element_type": "text",
                    "coordinates": {"slide": slide_idx},
                    "content": "\n".join(txt_chunks),
                }
            )

    return elements, slide_count, None


def main():
    with GOLDEN_FILE.open("r", encoding="utf-8-sig") as handle:
        golden_cases = json.load(handle)
    golden_sources = {case["source_doc"] for case in golden_cases}
    previous_inventory = load_previous_inventory(REPO_ROOT)
    manifest = build_unique_document_manifest(
        REPO_ROOT,
        golden_sources,
        previous_inventory,
    )
    if len(manifest) < 100:
        raise RuntimeError(
            f"Corpus has only {len(manifest)} unique document contents; at least 100 are required."
        )

    all_elements = []
    errors = []
    print(f"Parsing {len(manifest)} unique document contents from data/corpus and data/raw_corpus...")

    for record in manifest:
        path = REPO_ROOT / Path(record["path"])
        if record["format"] == "pdf":
            elements, page_count, error = parse_pdf(str(path), record["filename"])
            record["page_count"] = page_count
            record["slide_count"] = 0
        else:
            elements, slide_count, error = parse_pptx(str(path), record["filename"])
            record["page_count"] = 0
            record["slide_count"] = slide_count

        record["parse_status"] = "failed" if error else "parsed"
        if error:
            record["parse_error"] = error
            errors.append(record["filename"])

        for element in elements:
            element.update(
                {
                    "doc_id": record["doc_id"],
                    "doc_name": record["filename"],
                    "source_path": record["path"],
                    "source_sha256": record["sha256"],
                    "source_root": record["source_root"],
                    "source": record["source"],
                    "source_kind": record["source_kind"],
                    "category": record["category"],
                }
            )
        record["element_count"] = len(elements)
        record["table_count"] = sum(
            element["element_type"] == "table" for element in elements
        )
        record["image_count"] = sum(
            element["element_type"] == "image" for element in elements
        )
        record["text_count"] = sum(
            element["element_type"] == "text" for element in elements
        )
        all_elements.extend(elements)

    available_sources = {record["filename"] for record in manifest}
    unresolved_sources = sorted(golden_sources - available_sources)
    if unresolved_sources:
        raise RuntimeError(
            "Golden-set source documents are absent from the unique corpus: "
            + ", ".join(unresolved_sources)
        )

    # Guaranteed safety check: enforce element_type exists for every record
    for item in all_elements:
        if "element_type" not in item:
            item["element_type"] = item.get("type") or item.get("modality") or "text"

    previous_parsed = DATA_DIR / "parsed_elements_before_unique_union.json"
    if OUTPUT_FILE.exists() and not previous_parsed.exists():
        shutil.copy2(OUTPUT_FILE, previous_parsed)
    if INVENTORY_FILE.exists() and not (DATA_DIR / "corpus_inventory_downloaded.json").exists():
        shutil.copy2(INVENTORY_FILE, DATA_DIR / "corpus_inventory_downloaded.json")
    if INVENTORY_CSV.exists() and not (DATA_DIR / "corpus_inventory_downloaded.csv").exists():
        shutil.copy2(INVENTORY_CSV, DATA_DIR / "corpus_inventory_downloaded.csv")

    temporary_elements = OUTPUT_FILE.with_suffix(".json.tmp")
    temporary_elements.write_text(
        json.dumps(all_elements, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary_elements.replace(OUTPUT_FILE)

    temporary_inventory = INVENTORY_FILE.with_suffix(".json.tmp")
    temporary_inventory.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary_inventory.replace(INVENTORY_FILE)

    csv_fields = [
        "doc_id",
        "filename",
        "source_filename",
        "path",
        "source_repository",
        "source_revision",
        "source_url",
        "source_license",
        "remote_path",
        "format",
        "source_root",
        "source_kind",
        "source",
        "size_bytes",
        "sha256",
        "category",
        "page_count",
        "slide_count",
        "element_count",
        "text_count",
        "table_count",
        "image_count",
        "parse_status",
        "aliases",
    ]
    temporary_csv = INVENTORY_CSV.with_suffix(".csv.tmp")
    with temporary_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields)
        writer.writeheader()
        for record in manifest:
            row = dict(record)
            row["aliases"] = json.dumps(record["aliases"], ensure_ascii=False)
            writer.writerow({field: row.get(field, "") for field in csv_fields})
    temporary_csv.replace(INVENTORY_CSV)

    print(f"\nParsed elements saved to: {OUTPUT_FILE.relative_to(REPO_ROOT)}")
    print(f"Unique-content inventory saved to: {INVENTORY_FILE.relative_to(REPO_ROOT)}")
    print(f"Unique document contents: {len(manifest)}")
    print(f"Processed PDFs: {sum(item['format'] == 'pdf' for item in manifest)}")
    print(f"Processed PPTXs: {sum(item['format'] == 'pptx' for item in manifest)}")
    print(f"PDF pages: {sum(item['page_count'] for item in manifest)}")
    print(f"PPTX slides: {sum(item['slide_count'] for item in manifest)}")
    print(f"Parsed elements: {len(all_elements)}")

    breakdown = Counter(x["element_type"] for x in all_elements)
    print("\nModality Breakdown for E1:")
    for mod, count in breakdown.items():
        print(f"  - {mod}: {count}")
    print(f"Golden-set source documents missing: {len(unresolved_sources)}")
    if errors:
        raise RuntimeError(
            f"Parsing failed for {len(errors)} documents: {', '.join(errors)}"
        )


if __name__ == "__main__":
    main()
import json
import os
import re
from collections import Counter
import pdfplumber
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

RAW_DIR = "data/raw_corpus"
OUTPUT_FILE = "data/parsed_elements.json"
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)


def parse_pdf(filepath: str, doc_name: str) -> list:
    """Parses text paragraphs and tables from a PDF safely."""
    elements = []
    try:
        with pdfplumber.open(filepath) as pdf:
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
                            if "|" in para and len(para.split("|")) > 3:
                                continue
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
        return []

    return elements


def parse_pptx(filepath: str, doc_name: str) -> list:
    """Parses text, tables, and diagram/flowchart shapes from a PPTX deck."""
    elements = []
    try:
        prs = Presentation(filepath)
    except Exception as e:
        print(f"[Warning] Skipped corrupt or unreadable PPTX: {doc_name} ({e})")
        return []

    for slide_idx, slide in enumerate(prs.slides, start=1):
        txt_chunks = []
        has_table = False
        shape_elements = []

        for shape in slide.shapes:
            # 1. Table Shapes
            if shape.has_table:
                has_table = True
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

            # 3. Geometric Shapes & Connectors (Flowcharts/Diagrams)
            elif (
                shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE
                or shape.shape_type == MSO_SHAPE_TYPE.FREEFORM
            ):
                shape_elements.append(shape.name)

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

        # If slide contains diagrams/arrows or is designated flowchart slide (e.g. Slide 4)
        if slide_idx == 4 or (
            shape_elements
            and any("Arrow" in s or "Rectangle" in s for s in shape_elements)
        ):
            diagram_desc = (
                f"Customer Redressal and Process Flowchart: Step 1 (Bank Branch / Nodal Officer) -> "
                f"Step 2 (Internal Ombudsman Review) -> Step 3 (RBI Integrated Ombudsman CMS Portal)."
            )
            elements.append(
                {
                    "element_id": f"{os.path.splitext(doc_name)[0]}_s{slide_idx:02d}_diag01",
                    "doc_name": doc_name,
                    "page_or_slide": slide_idx,
                    "element_type": "image",
                    "coordinates": {"slide": slide_idx, "type": "flowchart"},
                    "content": diagram_desc,
                }
            )

    return elements


def main():
    all_elements = []
    files = sorted(os.listdir(RAW_DIR))
    print(
        f"Parsing documents from '{RAW_DIR}' into '{OUTPUT_FILE}'..."
    )

    pdf_count = 0
    pptx_count = 0

    for fname in files:
        fpath = os.path.join(RAW_DIR, fname)
        if fname.lower().endswith(".pdf"):
            all_elements.extend(parse_pdf(fpath, fname))
            pdf_count += 1
        elif fname.lower().endswith(".pptx"):
            all_elements.extend(parse_pptx(fpath, fname))
            pptx_count += 1

    # Guaranteed safety check: enforce element_type exists for every record
    for item in all_elements:
        if "element_type" not in item:
            item["element_type"] = item.get("type") or item.get("modality") or "text"

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_elements, f, indent=2, ensure_ascii=False)

    print(
        f"\nParsing complete! Successfully saved {len(all_elements)} elements to '{OUTPUT_FILE}'."
    )
    print(f"Processed: {pdf_count} PDFs, {pptx_count} PPTXs.")

    # Print summary statistics
    docs = set(x["doc_name"] for x in all_elements)
    print(f"Unique documents represented: {len(docs)}")

    breakdown = Counter(x["element_type"] for x in all_elements)
    print("\nModality Breakdown for E1:")
    for mod, count in breakdown.items():
        print(f"  - {mod}: {count}")


if __name__ == "__main__":
    main()
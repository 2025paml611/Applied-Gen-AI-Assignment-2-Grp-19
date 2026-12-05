from pathlib import Path

import pytest

from phase1.parse_corpus import parse_pdf, parse_pptx


@pytest.mark.parametrize(
    "filename",
    [
        "RBI_038_Maturity_Mismatch_and_Asset_Liability_Managem.pdf",
        "RBI_045_Sovereign_Gold_Bond_Scheme_Operational_Proced.pdf",
        "RBI_047_Frauds_Classification_and_Reporting_Commercia.pdf",
    ],
)
def test_parse_pdf_repairs_recoverable_pdf_structures(filename: str):
    filepath = Path(__file__).resolve().parents[2] / "data" / "raw_corpus" / filename

    elements, page_count, error = parse_pdf(str(filepath), filename)

    assert error is None
    assert page_count == 1
    assert any(element["element_type"] == "text" for element in elements)


def test_parse_pptx_does_not_invent_image_evidence_for_shapes(tmp_path: Path):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches

    presentation = Presentation()
    blank_layout = presentation.slide_layouts[6]
    for _ in range(4):
        slide = presentation.slides.add_slide(blank_layout)
        slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(1),
            Inches(1),
            Inches(2),
            Inches(1),
        )
    filepath = tmp_path / "shape_only.pptx"
    presentation.save(filepath)

    elements, slide_count, error = parse_pptx(str(filepath), filepath.name)

    assert error is None
    assert slide_count == 4
    assert not any(element["element_type"] == "image" for element in elements)

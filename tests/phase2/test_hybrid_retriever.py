from phase2.hybrid_retriever import HybridRetriever


def _element(
    element_id: str,
    modality: str,
    content: str,
    page_or_slide: int,
) -> dict:
    return {
        "element_id": element_id,
        "doc_id": "shared-document",
        "doc_name": "Shared regulatory document.pdf",
        "category": "normal",
        "doc_format": "pdf",
        "modality": modality,
        "page_or_slide": page_or_slide,
        "content": content,
    }


def _retriever() -> HybridRetriever:
    shared_content = "borrower disclosure requirement ratio threshold"
    return HybridRetriever(
        [
            _element("text-match", "text", shared_content, 1),
            _element("table-match", "table", shared_content, 2),
            _element("text-distractor-1", "text", "unrelated banking policy", 3),
            _element("text-distractor-2", "text", "separate payment system controls", 4),
        ]
    )


def test_text_query_downranks_table_chunks_without_table_intent():
    results = _retriever().retrieve("borrower disclosure requirement", top_k=2)

    assert [result.modality for result in results] == ["text", "table"]


def test_table_query_keeps_table_boost():
    results = _retriever().retrieve("what ratio threshold applies", top_k=2)

    assert [result.modality for result in results] == ["table", "text"]

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from phase2.retrieval_engine import RetrievalEngine


def test_retrieval_finds_inflation_source():
    engine = RetrievalEngine(source_kind="generated")
    results = engine.search(
        "What is the statutory headline inflation target?",
        top_k=5,
        use_memory=False,
    )
    expected_source = "RBI_Presentation_Monetary_Policy_Framework_2024.pptx"
    source_result = next(
        (result for result in results if result.doc_name == expected_source),
        None,
    )
    assert source_result is not None
    assert source_result.page_or_slide >= 1


def test_engine_defaults_to_public_archive_corpus():
    engine = RetrievalEngine()

    assert engine.source_kind == "archive-mirror"
    assert {item["source_kind"] for item in engine.elements} == {"archive-mirror"}
    assert len({item["doc_id"] for item in engine.elements}) == 119


def test_follow_up_memory_expands_query():
    engine = RetrievalEngine()
    engine.search("What is the RBI inflation target?", top_k=3)
    expanded = engine.memory.expanded_query("What is the tolerance band?")
    assert "inflation" in expanded.lower()
    assert "tolerance" in expanded.lower()


def test_context_contains_citation_fields():
    engine = RetrievalEngine()
    results = engine.search("KYC periodic updation cycle", top_k=3, use_memory=False)
    context = engine.format_context(results)
    assert "Source:" in context
    assert "Page/Slide:" in context

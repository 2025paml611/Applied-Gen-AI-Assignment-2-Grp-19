"""High-level Phase 2 retrieval engine."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from .corpus_store import load_corpus
from .hybrid_retriever import HybridRetriever, RetrievalResult
from .memory import ConversationMemory
from .cache import QueryCache


class RetrievalEngine:
    def __init__(
        self,
        repo_root: str | Path | None = None,
        source_kind: str | None = "archive-mirror",
        chunk_chars: int = 700,
    ):
        self.repo_root = Path(repo_root or Path(__file__).resolve().parent.parent)
        self.source_kind = source_kind
        self.elements = load_corpus(self.repo_root, source_kind=source_kind)
        self.retriever = HybridRetriever(self.elements, chunk_chars=chunk_chars)
        self.memory = ConversationMemory()
        self.cache = QueryCache(max_size=100)

    def search(
        self,
        query: str,
        top_k: int = 10,
        modality: str | None = None,
        doc_name: str | None = None,
        category: str | None = None,
        use_memory: bool = True,
    ) -> list[RetrievalResult]:

        expanded_query = self.memory.expanded_query(query) if use_memory else query

        # Include all retrieval parameters in the cache key.
        # This prevents results from different filters or fusion methods
        # from being incorrectly reused.
        cache_key = (
            expanded_query.strip().lower(),
            top_k,
            modality,
            doc_name,
            category,
            getattr(self.retriever, "fusion_method", "unknown"),
        )

        cache_hit, cached_results = self.cache.get(cache_key)

        if cache_hit:
            results = list(cached_results)
        else:
            results = self.retriever.retrieve(
                expanded_query,
                top_k=top_k,
                modality=modality,
                doc_name=doc_name,
                category=category,
            )

            self.cache.set(cache_key, list(results))

        if use_memory:
            self.memory.add(
                query,
                [result.citation() for result in results]
            )

        return results

    def format_context(self, results: Iterable[RetrievalResult]) -> str:
        blocks = []
        for result in results:
            blocks.append(
                f"[{result.modality.upper()} | "
                f"Source: {result.doc_name}, "
                f"Page/Slide: {result.page_or_slide}]\n{result.content}"
            )
        return "\n\n---\n\n".join(blocks)

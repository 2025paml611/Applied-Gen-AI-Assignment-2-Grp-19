"""Hybrid TF-IDF/BM25 retrieval with modality-aware reranking."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:[-+.][a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


@dataclass(frozen=True)
class RetrievalResult:
    element_id: str
    doc_id: str
    doc_name: str
    category: str
    doc_format: str
    modality: str
    page_or_slide: int
    content: str
    score: float

    def citation(self) -> str:
        return f"[Source: {self.doc_name}, Page/Slide: {self.page_or_slide}]"


class BM25Index:
    def __init__(self, documents: Sequence[str], k1: float = 1.5, b: float = 0.75):
        self.tokenized = [tokenize(document) for document in documents]
        self.doc_freq = Counter()
        self.doc_lengths = np.array([len(tokens) for tokens in self.tokenized], dtype=np.float32)
        self.avg_length = float(self.doc_lengths.mean()) if len(self.doc_lengths) else 1.0
        self.k1 = k1
        self.b = b

        for tokens in self.tokenized:
            self.doc_freq.update(set(tokens))

        self.doc_count = len(documents)
        self.term_frequencies = [Counter(tokens) for tokens in self.tokenized]

    def search(self, query: str) -> np.ndarray:
        scores = np.zeros(self.doc_count, dtype=np.float32)
        query_terms = set(tokenize(query))

        for term in query_terms:
            df = self.doc_freq.get(term, 0)
            if df == 0:
                continue
            idf = math.log(1 + (self.doc_count - df + 0.5) / (df + 0.5))
            for index, frequencies in enumerate(self.term_frequencies):
                frequency = frequencies.get(term, 0)
                if frequency == 0:
                    continue
                denominator = frequency + self.k1 * (
                    1 - self.b + self.b * self.doc_lengths[index] / max(self.avg_length, 1.0)
                )
                scores[index] += idf * (frequency * (self.k1 + 1)) / denominator
        return scores




def reciprocal_rank_fusion(
    score_lists: Sequence[np.ndarray],
    k: int = 60
) -> np.ndarray:
    """Combine ranked retrieval results using Reciprocal Rank Fusion."""

    if not score_lists:
        raise ValueError("At least one ranking is required")

    result = np.zeros(len(score_lists[0]), dtype=np.float64)

    for scores in score_lists:
        scores = np.asarray(scores)
        valid_indices = np.flatnonzero(scores > 0)

        ranked_indices = valid_indices[
            np.argsort(-scores[valid_indices], kind="stable")
        ]

        for rank, index in enumerate(ranked_indices, start=1):
            result[index] += 1.0 / (k + rank)

    return result


def split_into_chunks(content: str, max_chars: int = 700) -> list[str]:
    """Preserve regulatory clauses and attach section headings to clause i."""

    content = re.sub(r"[ \t]+", " ", content).strip()

    if not content:
        return []

    if len(content) <= max_chars:
        return [content]

    # Split before Roman-numbered clauses.
    sections = re.split(
        r"(?=(?<!\w)(?:i|ii|iii|iv|v|vi|vii|viii|ix|x)\.\s)",
        content,
        flags=re.IGNORECASE
    )

    sections = [section.strip() for section in sections if section.strip()]

    # Attach a numbered section heading to its first clause.
    if len(sections) >= 2:
        heading_pattern = r"^\d+(?:\.\d+)*\.\s+"

        if (
            re.match(heading_pattern, sections[0])
            and re.match(r"^i\.\s", sections[1], re.IGNORECASE)
        ):
            sections[1] = sections[0] + "\n" + sections[1]
            sections.pop(0)


    return sections


class HybridRetriever:
    def __init__(
        self,
        elements: Sequence[dict],
        fusion_method: str = 'weighted',
        chunk_chars: int = 700,
    ):
        self.elements = list(elements)

        if fusion_method not in {"weighted", "rrf"}:
            raise ValueError("fusion_method must be 'weighted' or 'rrf'")

        self.fusion_method = fusion_method
        if chunk_chars < 50:
            raise ValueError("chunk_chars must be at least 50")
        self.chunk_chars = chunk_chars

        if not self.elements:
            raise ValueError("Cannot build a retriever from an empty corpus")

        # Create paragraph-level retrieval chunks
        self.retrieval_units = []
        self.unit_to_element = []

        for element_index, item in enumerate(self.elements):

            content = str(item.get("content", ""))

            chunks = split_into_chunks(content, max_chars=self.chunk_chars)

            for chunk in chunks:

                self.retrieval_units.append({
                    "element_index": element_index,
                    "content": chunk
                })

                self.unit_to_element.append(element_index)

        # Build searchable documents from chunks
        self.documents = [
            " ".join([
                str(self.elements[unit["element_index"]].get("doc_name", "")),
                str(self.elements[unit["element_index"]].get("category", "")),
                str(self.elements[unit["element_index"]].get("modality", "")),
                unit["content"]
            ])
            for unit in self.retrieval_units
        ]

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_df=0.90,
        )

        self.tfidf = self.vectorizer.fit_transform(self.documents)
        self.bm25 = BM25Index(self.documents)

    @staticmethod
    def _normalize(scores: np.ndarray) -> np.ndarray:
        maximum = float(scores.max()) if len(scores) else 0.0
        minimum = float(scores.min()) if len(scores) else 0.0
        if maximum <= minimum:
            return np.zeros_like(scores)
        return (scores - minimum) / (maximum - minimum)

    def _modality_multiplier(self, query: str, modality: str) -> float:
        query_lower = query.lower()
        table_terms = ("ratio", "percentage", "rate", "threshold", "capital", "limit", "bps", "spread")
        image_terms = ("corridor", "diagram", "chart", "workflow", "process", "architecture", "timeline")

        if modality == "table" and any(term in query_lower for term in table_terms):
            return 1.18
        if modality == "table":
            return 0.65
        if modality == "image" and any(term in query_lower for term in image_terms):
            return 1.22
        return 1.0

    def retrieve(
    self,
    query: str,
    top_k: int = 10,
    modality: str | None = None,
    doc_name: str | None = None,
    category: str | None = None,
) -> list[RetrievalResult]:

        query_vector = self.vectorizer.transform([query])

        dense_scores = np.asarray(
            (self.tfidf @ query_vector.T).toarray()
        ).ravel()

        sparse_scores = self.bm25.search(query)

        if self.fusion_method == "rrf":
            fused = reciprocal_rank_fusion(
                [dense_scores, sparse_scores],
                k=60
            )
        else:
            normalized_tfidf = self._normalize(dense_scores)
            normalized_bm25 = self._normalize(sparse_scores)

            fused = (
                0.65 * normalized_tfidf
                + 0.35 * normalized_bm25
            )

        candidates = []

        for unit_index, unit in enumerate(self.retrieval_units):

            element_index = unit["element_index"]
            item = self.elements[element_index]

            if modality and item["modality"] != modality.lower():
                continue

            if doc_name and item["doc_name"].lower() != doc_name.lower():
                continue

            if category and item["category"].lower() != category.lower():
                continue

            score = float(fused[unit_index])

            score *= self._modality_multiplier(
                query,
                item["modality"]
            )

            candidates.append((unit_index, score))

        candidates.sort(key=lambda pair: pair[1], reverse=True)

        selected = candidates[:max(top_k * 3, top_k)]

        if not selected:
            return []

        reranked = self._rerank(query, selected, top_k)

        results = []

        for unit_index, score in reranked:

            unit = self.retrieval_units[unit_index]
            item = self.elements[unit["element_index"]]

            results.append(
                RetrievalResult(
                    element_id=str(item.get("element_id", "")),
                    doc_id=str(item.get("doc_id", "")),
                    doc_name=str(item.get("doc_name", "")),
                    category=str(item.get("category", "")),
                    doc_format=str(item.get("doc_format", "")),
                    modality=str(item.get("modality", "text")),
                    page_or_slide=int(item.get("page_or_slide", 0) or 0),
                    content=unit["content"],
                    score=score,
                )
            )

        return results
    
    def _rerank(
    self,
    query: str,
    candidates: Sequence[tuple[int, float]],
    top_k: int,
) -> list[tuple[int, float]]:

        remaining = list(candidates)
        selected = []

        while remaining and len(selected) < top_k:

            if not selected:
                best = max(remaining, key=lambda pair: pair[1])

            else:
                best = None
                best_score = -math.inf

                for candidate in remaining:

                    unit_index, relevance = candidate

                    element_index = self.unit_to_element[unit_index]
                    item = self.elements[element_index]

                    candidate_page = (
                        item["doc_name"],
                        item["page_or_slide"]
                    )

                    max_similarity = 0.0

                    for chosen_index, _ in selected:

                        chosen_element_index = self.unit_to_element[chosen_index]
                        chosen_item = self.elements[chosen_element_index]

                        chosen_page = (
                            chosen_item["doc_name"],
                            chosen_item["page_or_slide"]
                        )

                        if candidate_page == chosen_page:
                            max_similarity = 1.0
                            break

                    mmr_score = 0.82 * relevance - 0.18 * max_similarity

                    if mmr_score > best_score:
                        best_score = mmr_score
                        best = candidate

            if best is None:
                break

            selected.append(best)
            remaining.remove(best)

        return selected

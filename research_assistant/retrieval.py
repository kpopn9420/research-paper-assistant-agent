from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .domain import SearchResult
from .storage import PaperStore


class HybridRetriever:
    """Zero-cost word + character vector retrieval for the public demo."""

    def __init__(self, store: PaperStore):
        self.store = store

    def search(self, query: str, limit: int = 5, paper_ids: set[str] | None = None) -> list[SearchResult]:
        chunks = self.store.list_chunks()
        if paper_ids:
            chunks = [chunk for chunk in chunks if chunk.paper_id in paper_ids]
        if not chunks or not query.strip():
            return []

        documents = [chunk.content for chunk in chunks]
        word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        word_matrix = word.fit_transform(documents + [query])
        char_matrix = char.fit_transform(documents + [query])
        word_scores = cosine_similarity(word_matrix[-1], word_matrix[:-1]).ravel()
        char_scores = cosine_similarity(char_matrix[-1], char_matrix[:-1]).ravel()
        scores = 0.7 * word_scores + 0.3 * char_scores

        ranked = np.argsort(scores)[::-1]
        results: list[SearchResult] = []
        seen_papers: set[str] = set()
        for index in ranked:
            chunk = chunks[int(index)]
            if chunk.paper_id in seen_papers or scores[index] <= 0:
                continue
            paper = self.store.get_paper(chunk.paper_id)
            if paper is None:
                continue
            results.append(SearchResult(paper=paper, chunk=chunk, score=float(scores[index])))
            seen_papers.add(chunk.paper_id)
            if len(results) >= limit:
                break
        return results


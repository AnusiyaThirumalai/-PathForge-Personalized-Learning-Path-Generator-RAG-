"""
Retrieval pipeline: query -> embedding -> vector search -> filtered top-K
documents. This is the "R" in RAG.
"""
from __future__ import annotations

from typing import Any

from app.rag.embeddings import get_embedder
from app.rag.vector_store import get_vector_store


class Retriever:
    def __init__(self) -> None:
        self._embedder = get_embedder()
        self._store = get_vector_store()

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        difficulty: str | None = None,
        required_skills: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        query_vector = self._embedder.embed_query(query)
        filters = {
            "category": category,
            "difficulty": difficulty,
            "required_skills": required_skills,
        }
        return self._store.query(query_vector, top_k=top_k, filters=filters)

    def retrieve_by_categories(
        self, query: str, categories: list[str], top_k_per_category: int = 3
    ) -> dict[str, list[dict[str, Any]]]:
        return {cat: self.retrieve(query, top_k=top_k_per_category, category=cat) for cat in categories}

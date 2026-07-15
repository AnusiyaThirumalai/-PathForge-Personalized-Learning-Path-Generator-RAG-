"""
Vector store abstraction.

- LocalVectorStore: in-process cosine-similarity search over numpy arrays,
  persisted to disk as JSON+NPY. Zero external dependencies, used by default
  so `VECTOR_STORE_BACKEND=local` gives a fully working RAG pipeline out of
  the box (useful for local dev, tests, and demos).
- PineconeVectorStore: production-grade backend using Pinecone. Activate
  with `VECTOR_STORE_BACKEND=pinecone` and a valid PINECONE_API_KEY.

Both implement the same interface: `upsert(documents)` and
`query(vector, top_k, filters) -> list[dict]`.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from app.core.config import settings


class VectorStore(Protocol):
    def upsert(self, documents: list[dict[str, Any]], vectors: list[list[float]]) -> None: ...
    def query(
        self, vector: list[float], top_k: int = 5, filters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]: ...


def _matches_filters(metadata: dict[str, Any], filters: dict[str, Any] | None) -> bool:
    if not filters:
        return True
    for key, value in filters.items():
        if value is None:
            continue
        meta_value = metadata.get(key)
        if isinstance(value, list):
            # e.g. required_skills filter: any overlap counts as a match
            if isinstance(meta_value, list):
                if not (set(v.lower() for v in value) & set(v.lower() for v in meta_value)):
                    return False
            elif meta_value not in value:
                return False
        else:
            if isinstance(meta_value, str) and isinstance(value, str):
                if meta_value.lower() != value.lower():
                    return False
            elif meta_value != value:
                return False
    return True


class LocalVectorStore:
    _DIR = Path(__file__).resolve().parent.parent / "data" / "vector_store"

    def __init__(self) -> None:
        self._DIR.mkdir(parents=True, exist_ok=True)
        self._meta_path = self._DIR / "metadata.json"
        self._vec_path = self._DIR / "vectors.npy"
        self._documents: list[dict[str, Any]] = []
        self._vectors: np.ndarray | None = None
        self._load()

    def _load(self) -> None:
        if self._meta_path.exists() and self._vec_path.exists():
            self._documents = json.loads(self._meta_path.read_text())
            self._vectors = np.load(self._vec_path)

    def _persist(self) -> None:
        self._meta_path.write_text(json.dumps(self._documents))
        if self._vectors is not None:
            np.save(self._vec_path, self._vectors)

    def upsert(self, documents: list[dict[str, Any]], vectors: list[list[float]]) -> None:
        new_vectors = np.array(vectors, dtype=np.float32)
        existing_ids = {d["external_id"]: i for i, d in enumerate(self._documents)}

        if self._vectors is None:
            self._vectors = np.zeros((0, new_vectors.shape[1]), dtype=np.float32)

        for doc, vec in zip(documents, new_vectors):
            if doc["external_id"] in existing_ids:
                idx = existing_ids[doc["external_id"]]
                self._documents[idx] = doc
                self._vectors[idx] = vec
            else:
                self._documents.append(doc)
                self._vectors = np.vstack([self._vectors, vec[None, :]])
        self._persist()

    def query(
        self, vector: list[float], top_k: int = 5, filters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        if not self._documents or self._vectors is None or len(self._documents) == 0:
            return []

        query_vec = np.array(vector, dtype=np.float32)
        # cosine similarity
        norms = np.linalg.norm(self._vectors, axis=1) * (np.linalg.norm(query_vec) + 1e-9)
        norms[norms == 0] = 1e-9
        scores = (self._vectors @ query_vec) / norms

        candidates = []
        for doc, score in zip(self._documents, scores):
            if _matches_filters(doc, filters):
                candidates.append((doc, float(score)))

        candidates.sort(key=lambda x: x[1], reverse=True)
        results = []
        for doc, score in candidates[:top_k]:
            result = dict(doc)
            result["score"] = round(score, 4)
            results.append(result)
        return results

    def clear(self) -> None:
        self._documents = []
        self._vectors = None
        if self._meta_path.exists():
            self._meta_path.unlink()
        if self._vec_path.exists():
            self._vec_path.unlink()


class PineconeVectorStore:
    """Production vector store backed by Pinecone."""

    def __init__(self) -> None:
        from pinecone import Pinecone, ServerlessSpec

        self._pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        existing = [idx.name for idx in self._pc.list_indexes()]
        if settings.PINECONE_INDEX_NAME not in existing:
            self._pc.create_index(
                name=settings.PINECONE_INDEX_NAME,
                dimension=1536,  # matches text-embedding-3-small
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region=settings.PINECONE_ENVIRONMENT),
            )
        self._index = self._pc.Index(settings.PINECONE_INDEX_NAME)

    def upsert(self, documents: list[dict[str, Any]], vectors: list[list[float]]) -> None:
        items = [
            (doc["external_id"], vec, doc) for doc, vec in zip(documents, vectors)
        ]
        self._index.upsert(vectors=items)

    def query(
        self, vector: list[float], top_k: int = 5, filters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        pinecone_filter = {k: {"$eq": v} for k, v in (filters or {}).items() if v}
        response = self._index.query(
            vector=vector, top_k=top_k, include_metadata=True, filter=pinecone_filter or None
        )
        results = []
        for match in response.matches:
            item = dict(match.metadata)
            item["score"] = match.score
            results.append(item)
        return results


def get_vector_store() -> VectorStore:
    if settings.VECTOR_STORE_BACKEND == "pinecone" and settings.PINECONE_API_KEY:
        return PineconeVectorStore()
    return LocalVectorStore()

"""
Embedding backends.

Two implementations behind a common interface:

- OpenAIEmbedder: calls OpenAI's embedding API (text-embedding-3-small by
  default). Used automatically when OPENAI_API_KEY is set.
- LocalTfidfEmbedder: a dependency-light TF-IDF vectorizer that runs fully
  offline. Used as the default so the whole RAG pipeline is runnable and
  testable without any API keys or network access. It is fit once over the
  knowledge-base corpus at ingestion time and reused for queries.

Swap backends via VECTOR_STORE_BACKEND / OPENAI_API_KEY in .env — no other
code needs to change because both implement `.embed(texts) -> list[list[float]]`.
"""
from __future__ import annotations

import pickle
from pathlib import Path
from typing import Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import settings


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class OpenAIEmbedder:
    """Production embedder backed by the OpenAI API."""

    def __init__(self) -> None:
        from openai import OpenAI

        self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self._model = settings.OPENAI_EMBEDDING_MODEL

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


class LocalTfidfEmbedder:
    """
    Offline embedder used by default. Fits a TF-IDF vocabulary over the
    knowledge-base corpus once, then produces dense vectors for any text
    (queries included) by transforming with the fitted vectorizer.
    """

    _STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "tfidf_state.pkl"

    def __init__(self) -> None:
        self._vectorizer: TfidfVectorizer | None = None
        if self._STATE_PATH.exists():
            with open(self._STATE_PATH, "rb") as f:
                self._vectorizer = pickle.load(f)

    def fit(self, corpus: list[str]) -> None:
        self._vectorizer = TfidfVectorizer(stop_words="english", max_features=4096)
        self._vectorizer.fit(corpus)
        self._STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(self._STATE_PATH, "wb") as f:
            pickle.dump(self._vectorizer, f)

    def _ensure_fitted(self, fallback_texts: list[str] | None = None) -> None:
        if self._vectorizer is None:
            self.fit(fallback_texts or [""])

    def embed(self, texts: list[str]) -> list[list[float]]:
        self._ensure_fitted(texts)
        matrix = self._vectorizer.transform(texts)
        return matrix.toarray().astype(np.float32).tolist()

    def embed_query(self, text: str) -> list[float]:
        self._ensure_fitted([text])
        return self._vectorizer.transform([text]).toarray().astype(np.float32).tolist()[0]


def get_embedder() -> Embedder:
    if settings.llm_enabled:
        return OpenAIEmbedder()
    return LocalTfidfEmbedder()

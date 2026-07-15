"""
Ingestion pipeline: reads the JSON learning-resource catalog, writes a
relational mirror into Postgres/SQLite, embeds each document, and upserts
into the configured vector store. This is what the admin panel's
"rebuild vector database" action calls, and what `scripts/seed.py` runs on
first setup.
"""
from __future__ import annotations

from pathlib import Path
from sqlalchemy.orm import Session

from app.db.models import LearningResource
from app.rag.document_loader import document_to_embedding_text, load_json
from app.rag.embeddings import get_embedder
from app.rag.vector_store import get_vector_store

_DEFAULT_CATALOG = Path(__file__).resolve().parent.parent / "data" / "learning_resources.json"


def ingest_catalog(db: Session, catalog_path: str | Path = _DEFAULT_CATALOG) -> int:
    documents = load_json(catalog_path)

    # 1. Relational mirror (upsert by external_id)
    for doc in documents:
        existing = (
            db.query(LearningResource).filter_by(external_id=doc["external_id"]).first()
        )
        if existing:
            for key, value in doc.items():
                setattr(existing, key, value)
        else:
            db.add(LearningResource(**doc))
    db.commit()

    # 2. Vector store
    embedder = get_embedder()
    texts = [document_to_embedding_text(d) for d in documents]

    # The local TF-IDF embedder needs to be fit over the whole corpus first
    if hasattr(embedder, "fit"):
        embedder.fit(texts)

    vectors = embedder.embed(texts)
    store = get_vector_store()
    store.upsert(documents, vectors)

    return len(documents)

"""
One-off setup script.

Usage:
    python scripts/seed.py

Creates all DB tables (if missing) and ingests the sample learning-resource
catalog (app/data/learning_resources.json) into both the relational DB and
the vector store. Safe to re-run — ingestion is idempotent (upsert by
external_id).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.database import SessionLocal, init_db
from app.services.ingestion import ingest_catalog


def main() -> None:
    print("Initializing database tables...")
    init_db()

    db = SessionLocal()
    try:
        print("Ingesting sample learning-resource catalog into DB + vector store...")
        count = ingest_catalog(db)
        print(f"Done. Ingested {count} resources.")
    finally:
        db.close()


if __name__ == "__main__":
    main()

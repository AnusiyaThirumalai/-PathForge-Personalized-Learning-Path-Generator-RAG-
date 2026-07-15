from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.database import get_db
from app.db.models import LearningResource, User
from app.services.ingestion import ingest_catalog

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/rebuild-vector-db")
def rebuild_vector_db(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    count = ingest_catalog(db)
    return {"message": f"Rebuilt vector database with {count} resources"}


@router.get("/resources")
def list_resources(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    return db.query(LearningResource).limit(500).all()


@router.get("/users")
def list_users(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    users = db.query(User).all()
    return [{"id": u.id, "name": u.name, "email": u.email, "career_goal": u.career_goal} for u in users]


@router.get("/analytics")
def analytics(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    from app.db.models import ProgressEntry, Roadmap

    return {
        "total_users": db.query(User).count(),
        "total_roadmaps": db.query(Roadmap).count(),
        "total_resources": db.query(LearningResource).count(),
        "total_progress_entries": db.query(ProgressEntry).count(),
    }

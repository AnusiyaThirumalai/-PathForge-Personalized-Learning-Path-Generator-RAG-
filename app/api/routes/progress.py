from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import ProgressEntry, Roadmap, RoadmapWeek, User
from app.schemas.schemas import ProgressOut, ProgressUpdate

router = APIRouter(prefix="/api/progress", tags=["progress"])


@router.put("/update", response_model=ProgressOut)
def update_progress(
    payload: ProgressUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    entry = ProgressEntry(
        user_id=user.id,
        item_type=payload.item_type,
        item_ref=payload.item_ref,
        status=payload.status,
    )
    db.add(entry)

    # If the completed item matches a topic in the active roadmap, mark that week complete
    if payload.status == "completed":
        active_roadmap = (
            db.query(Roadmap)
            .filter(Roadmap.user_id == user.id, Roadmap.is_active == True)  # noqa: E712
            .first()
        )
        if active_roadmap:
            for week in active_roadmap.weeks:
                if payload.item_ref in week.topics or payload.item_ref == week.mini_project:
                    week.is_completed = True

    db.commit()
    db.refresh(entry)
    return entry


@router.get("", response_model=list[ProgressOut])
def list_progress(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (
        db.query(ProgressEntry)
        .filter(ProgressEntry.user_id == user.id)
        .order_by(ProgressEntry.completed_at.desc())
        .all()
    )

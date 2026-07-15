from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import ProgressEntry, Roadmap, User, UserSkill
from app.schemas.schemas import DashboardOut
from app.services import skill_gap

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardOut)
def get_dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    current_skills = [s.skill_name for s in db.query(UserSkill).filter(UserSkill.user_id == user.id)]

    missing_skills: list[str] = []
    progress_percentage = 0.0
    if user.career_goal:
        gap = skill_gap.analyze(current_skills, user.career_goal)
        missing_skills = gap["missing_skills"]
        progress_percentage = gap["completion_percentage"]

    active_roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == user.id, Roadmap.is_active == True)  # noqa: E712
        .first()
    )
    completed_weeks = sum(1 for w in active_roadmap.weeks if w.is_completed) if active_roadmap else 0
    total_weeks = len(active_roadmap.weeks) if active_roadmap else 0

    recent_progress = (
        db.query(ProgressEntry)
        .filter(ProgressEntry.user_id == user.id)
        .order_by(ProgressEntry.completed_at.desc())
        .limit(10)
        .all()
    )

    return DashboardOut(
        career_goal=user.career_goal,
        current_skills=current_skills,
        missing_skills=missing_skills,
        progress_percentage=progress_percentage,
        active_roadmap_id=active_roadmap.id if active_roadmap else None,
        completed_weeks=completed_weeks,
        total_weeks=total_weeks,
        recent_progress=recent_progress,
    )

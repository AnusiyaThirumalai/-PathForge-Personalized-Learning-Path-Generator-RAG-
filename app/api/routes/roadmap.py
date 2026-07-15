from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import Roadmap, RoadmapWeek, User
from app.rag.roadmap_generator import RoadmapGenerator
from app.schemas.schemas import RoadmapGenerateRequest, RoadmapOut
from app.services import skill_gap

router = APIRouter(prefix="/api", tags=["roadmap"])
_generator = RoadmapGenerator()


def _persist_roadmap(db: Session, user: User, career_goal: str, missing_skills: list[str], plan: dict) -> Roadmap:
    # deactivate previous roadmaps for this user
    db.query(Roadmap).filter(Roadmap.user_id == user.id, Roadmap.is_active == True).update(  # noqa: E712
        {"is_active": False}
    )

    roadmap = Roadmap(
        user_id=user.id,
        career_goal=career_goal,
        missing_skills=missing_skills,
        generated_by=plan.get("generated_by", "rule-based"),
        is_active=True,
    )
    db.add(roadmap)
    db.flush()  # get roadmap.id

    for week in plan["weeks"]:
        db.add(
            RoadmapWeek(
                roadmap_id=roadmap.id,
                week_number=week["week_number"],
                topics=week["topics"],
                learning_objectives=week["learning_objectives"],
                resources=week["resources"],
                mini_project=week["mini_project"],
                expected_outcome=week["expected_outcome"],
                is_completed=False,
            )
        )
    db.commit()
    db.refresh(roadmap)
    return roadmap


@router.post("/generate-roadmap", response_model=RoadmapOut)
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    gap = skill_gap.analyze(payload.current_skills, payload.career_goal)
    plan = _generator.generate(
        current_skills=payload.current_skills,
        missing_skills=gap["missing_skills"],
        career_goal=payload.career_goal,
        weeks=payload.weeks,
    )
    roadmap = _persist_roadmap(db, user, payload.career_goal, gap["missing_skills"], plan)

    # keep the user's stored career goal in sync
    user.career_goal = payload.career_goal
    db.commit()

    return roadmap


@router.get("/roadmap/active", response_model=RoadmapOut)
def get_active_roadmap(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == user.id, Roadmap.is_active == True)  # noqa: E712
        .order_by(Roadmap.created_at.desc())
        .first()
    )
    if not roadmap:
        raise HTTPException(status_code=404, detail="No active roadmap found. Generate one first.")
    return roadmap


@router.post("/roadmap/regenerate", response_model=RoadmapOut)
def regenerate_roadmap(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """
    Regenerates the roadmap, excluding skills/topics already marked complete
    in prior roadmap weeks, and using the user's current stored skills.
    """
    from app.db.models import UserSkill

    if not user.career_goal:
        raise HTTPException(status_code=400, detail="User has no career goal set")

    current_skills = [s.skill_name for s in db.query(UserSkill).filter(UserSkill.user_id == user.id)]

    # completed topics across all prior roadmaps become "known" skills too
    completed_topics = []
    for week in (
        db.query(RoadmapWeek)
        .join(Roadmap)
        .filter(Roadmap.user_id == user.id, RoadmapWeek.is_completed == True)  # noqa: E712
    ):
        completed_topics.extend(week.topics)

    effective_skills = list(set(current_skills) | set(completed_topics))
    gap = skill_gap.analyze(effective_skills, user.career_goal)

    plan = _generator.generate(
        current_skills=effective_skills,
        missing_skills=gap["missing_skills"],
        career_goal=user.career_goal,
        weeks=max(4, len(gap["missing_skills"])),
    )
    roadmap = _persist_roadmap(db, user, user.career_goal, gap["missing_skills"], plan)
    return roadmap

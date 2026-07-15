from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import User, UserSkill
from app.schemas.schemas import SkillAnalysisRequest, SkillAnalysisResponse, SkillIn
from app.services import skill_gap

router = APIRouter(prefix="/api", tags=["skills"])


@router.post("/analyze-skills", response_model=SkillAnalysisResponse)
def analyze_skills(payload: SkillAnalysisRequest):
    result = skill_gap.analyze(payload.current_skills, payload.career_goal)
    return result


@router.get("/skills/roles")
def list_roles():
    return {"roles": skill_gap.list_supported_roles()}


@router.post("/skills", status_code=201)
def add_skill(payload: SkillIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    skill = UserSkill(user_id=user.id, skill_name=payload.skill_name, proficiency=payload.proficiency)
    db.add(skill)
    db.commit()
    return {"message": "Skill added"}


@router.get("/skills")
def list_my_skills(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    skills = db.query(UserSkill).filter(UserSkill.user_id == user.id).all()
    return [{"skill_name": s.skill_name, "proficiency": s.proficiency, "source": s.source} for s in skills]

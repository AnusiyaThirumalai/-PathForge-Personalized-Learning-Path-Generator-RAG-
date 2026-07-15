from fastapi import APIRouter

from app.rag.retriever import Retriever
from app.schemas.schemas import RecommendationRequest

router = APIRouter(prefix="/api", tags=["recommendations"])
_retriever = Retriever()


def _build_query(payload: RecommendationRequest) -> str:
    return f"{payload.career_goal} resources for skills: {', '.join(payload.current_skills)}"


@router.post("/recommend-courses")
def recommend_courses(payload: RecommendationRequest):
    results = _retriever.retrieve(_build_query(payload), top_k=payload.top_k, category="course")
    return {"results": results}


@router.post("/recommend-projects")
def recommend_projects(payload: RecommendationRequest):
    results = _retriever.retrieve(_build_query(payload), top_k=payload.top_k, category="project")
    return {"results": results}


@router.post("/recommend-certifications")
def recommend_certifications(payload: RecommendationRequest):
    results = _retriever.retrieve(_build_query(payload), top_k=payload.top_k, category="certification")
    return {"results": results}

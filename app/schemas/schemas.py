"""Pydantic schemas for request/response validation."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# ---------- Auth ----------
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=6)
    career_goal: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    career_goal: str | None

    class Config:
        from_attributes = True


# ---------- Skills ----------
class SkillIn(BaseModel):
    skill_name: str
    proficiency: str = "beginner"


class SkillAnalysisRequest(BaseModel):
    current_skills: list[str]
    career_goal: str


class SkillAnalysisResponse(BaseModel):
    career_goal: str
    matched_skills: list[str]
    missing_skills: list[str]
    completion_percentage: float


# ---------- Resources / Recommendations ----------
class ResourceOut(BaseModel):
    external_id: str
    title: str
    category: str
    difficulty: str
    estimated_hours: float
    required_skills: list[str]
    provider: str
    url: str
    description: str
    score: float | None = None


class RecommendationRequest(BaseModel):
    career_goal: str
    current_skills: list[str] = []
    top_k: int = 5


# ---------- Roadmap ----------
class RoadmapGenerateRequest(BaseModel):
    current_skills: list[str]
    career_goal: str
    weeks: int = 8


class RoadmapWeekOut(BaseModel):
    week_number: int
    topics: list[str]
    learning_objectives: list[str]
    resources: list[dict]
    mini_project: str
    expected_outcome: str
    is_completed: bool

    class Config:
        from_attributes = True


class RoadmapOut(BaseModel):
    id: int
    career_goal: str
    missing_skills: list[str]
    generated_by: str
    created_at: datetime
    is_active: bool
    weeks: list[RoadmapWeekOut]

    class Config:
        from_attributes = True


# ---------- Progress ----------
class ProgressUpdate(BaseModel):
    item_type: str  # lesson/project/certification
    item_ref: str
    status: str = "completed"


class ProgressOut(BaseModel):
    item_type: str
    item_ref: str
    status: str
    completed_at: datetime

    class Config:
        from_attributes = True


# ---------- Dashboard ----------
class DashboardOut(BaseModel):
    career_goal: str | None
    current_skills: list[str]
    missing_skills: list[str]
    progress_percentage: float
    active_roadmap_id: int | None
    completed_weeks: int
    total_weeks: int
    recent_progress: list[ProgressOut]

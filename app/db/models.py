"""
Core database schema.

Tables: users, user_skills, roadmaps, roadmap_weeks, progress_entries,
recommendations. Learning resources (courses/projects/certifications) live
primarily in the vector store, but a lightweight relational mirror is kept
here (`learning_resources`) so the admin panel / analytics can query them
without round-tripping through the vector DB.
"""
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    career_goal: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    skills: Mapped[list["UserSkill"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    roadmaps: Mapped[list["Roadmap"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    progress_entries: Mapped[list["ProgressEntry"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class UserSkill(Base):
    __tablename__ = "user_skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    skill_name: Mapped[str] = mapped_column(String(120))
    proficiency: Mapped[str] = mapped_column(String(30), default="beginner")  # beginner/intermediate/advanced
    source: Mapped[str] = mapped_column(String(30), default="manual")  # manual/resume/github

    user: Mapped["User"] = relationship(back_populates="skills")


class LearningResource(Base):
    """Relational mirror of the vector-store documents (for admin/analytics)."""

    __tablename__ = "learning_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(50))  # course/project/certification/book/article/interview
    difficulty: Mapped[str] = mapped_column(String(30))  # beginner/intermediate/advanced
    estimated_hours: Mapped[float] = mapped_column(Float, default=0)
    required_skills: Mapped[list] = mapped_column(JSON, default=list)
    provider: Mapped[str] = mapped_column(String(120), default="")
    url: Mapped[str] = mapped_column(String(500), default="")
    description: Mapped[str] = mapped_column(Text, default="")


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    career_goal: Mapped[str] = mapped_column(String(120))
    missing_skills: Mapped[list] = mapped_column(JSON, default=list)
    generated_by: Mapped[str] = mapped_column(String(20), default="rule-based")  # rule-based/llm
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    user: Mapped["User"] = relationship(back_populates="roadmaps")
    weeks: Mapped[list["RoadmapWeek"]] = relationship(
        back_populates="roadmap", cascade="all, delete-orphan", order_by="RoadmapWeek.week_number"
    )


class RoadmapWeek(Base):
    __tablename__ = "roadmap_weeks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    roadmap_id: Mapped[int] = mapped_column(ForeignKey("roadmaps.id"))
    week_number: Mapped[int] = mapped_column(Integer)
    topics: Mapped[list] = mapped_column(JSON, default=list)
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list)
    resources: Mapped[list] = mapped_column(JSON, default=list)  # list of resource dicts
    mini_project: Mapped[str] = mapped_column(Text, default="")
    expected_outcome: Mapped[str] = mapped_column(Text, default="")
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)

    roadmap: Mapped["Roadmap"] = relationship(back_populates="weeks")


class ProgressEntry(Base):
    __tablename__ = "progress_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    item_type: Mapped[str] = mapped_column(String(30))  # lesson/project/certification
    item_ref: Mapped[str] = mapped_column(String(255))  # title or external_id
    status: Mapped[str] = mapped_column(String(20), default="completed")
    completed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="progress_entries")

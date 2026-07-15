"""
FastAPI application entrypoint.

Wires together auth, skills, roadmap, recommendation, progress, dashboard,
and admin routers. CORS is open for local frontend dev; tighten
`allow_origins` before deploying to production.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, auth, courses, dashboard, progress, roadmap, skills
from app.core.config import settings
from app.db.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered career mentor: skill-gap analysis, RAG-based "
    "resource retrieval, and personalized weekly learning roadmaps.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(skills.router)
app.include_router(roadmap.router)
app.include_router(courses.router)
app.include_router(progress.router)
app.include_router(dashboard.router)
app.include_router(admin.router)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "llm_enabled": settings.llm_enabled}

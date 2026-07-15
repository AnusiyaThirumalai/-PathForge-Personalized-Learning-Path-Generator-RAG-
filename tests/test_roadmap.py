import pytest

from app.services.ingestion import ingest_catalog
from tests.conftest import TestingSessionLocal


@pytest.fixture(scope="module", autouse=True)
def ingest_sample_catalog():
    """Ensures the vector store has data before RAG-dependent tests run."""
    db = TestingSessionLocal()
    try:
        ingest_catalog(db)
    finally:
        db.close()


def test_generate_roadmap(client, auth_headers):
    response = client.post(
        "/api/generate-roadmap",
        json={
            "current_skills": ["Python", "SQL"],
            "career_goal": "Machine Learning Engineer",
            "weeks": 3,
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["career_goal"] == "Machine Learning Engineer"
    assert len(body["weeks"]) == 3
    assert body["generated_by"] in ("rule-based", "llm")
    for week in body["weeks"]:
        assert week["topics"]
        assert "mini_project" in week


def test_generate_roadmap_requires_auth(client):
    response = client.post(
        "/api/generate-roadmap",
        json={"current_skills": [], "career_goal": "Data Scientist", "weeks": 2},
    )
    assert response.status_code == 401


def test_get_active_roadmap(client, auth_headers):
    client.post(
        "/api/generate-roadmap",
        json={"current_skills": ["Python"], "career_goal": "Data Analyst", "weeks": 2},
        headers=auth_headers,
    )
    response = client.get("/api/roadmap/active", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["is_active"] is True


def test_regenerate_roadmap_excludes_completed_topics(client, auth_headers):
    gen = client.post(
        "/api/generate-roadmap",
        json={"current_skills": ["Python", "SQL"], "career_goal": "Machine Learning Engineer", "weeks": 4},
        headers=auth_headers,
    )
    first_missing = set(gen.json()["missing_skills"])
    first_topic = gen.json()["weeks"][0]["topics"][0]

    client.put(
        "/api/progress/update",
        json={"item_type": "lesson", "item_ref": first_topic, "status": "completed"},
        headers=auth_headers,
    )

    regen = client.post("/api/roadmap/regenerate", headers=auth_headers)
    assert regen.status_code == 200
    second_missing = set(regen.json()["missing_skills"])
    # the completed topic should no longer be a gap (unless a role requires it more than once)
    assert first_topic not in second_missing or first_topic not in first_missing


def test_recommend_courses(client):
    response = client.post(
        "/api/recommend-courses",
        json={"career_goal": "Machine Learning Engineer", "current_skills": ["Python"], "top_k": 3},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) <= 3
    for r in results:
        assert r["category"] == "course"


def test_recommend_projects_and_certifications(client):
    proj = client.post(
        "/api/recommend-projects",
        json={"career_goal": "Machine Learning Engineer", "current_skills": [], "top_k": 2},
    )
    cert = client.post(
        "/api/recommend-certifications",
        json={"career_goal": "Machine Learning Engineer", "current_skills": [], "top_k": 2},
    )
    assert proj.status_code == 200
    assert cert.status_code == 200

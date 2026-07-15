from app.services import skill_gap


def test_skill_gap_service_directly():
    result = skill_gap.analyze(["Python", "SQL"], "Data Analyst")
    assert "SQL" in result["matched_skills"]
    assert "Python" in result["matched_skills"]
    assert result["completion_percentage"] > 0


def test_skill_gap_unknown_role_returns_empty():
    result = skill_gap.analyze(["Python"], "Underwater Basket Weaver")
    assert result["missing_skills"] == []
    assert result["matched_skills"] == []
    assert result["completion_percentage"] == 0.0


def test_analyze_skills_endpoint(client):
    response = client.post(
        "/api/analyze-skills",
        json={"current_skills": ["Python", "SQL", "Pandas"], "career_goal": "Machine Learning Engineer"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "Machine Learning" in body["missing_skills"]
    assert "Python" in body["matched_skills"]


def test_list_supported_roles(client):
    response = client.get("/api/skills/roles")
    assert response.status_code == 200
    assert "machine learning engineer" in response.json()["roles"]


def test_add_and_list_skills(client, auth_headers):
    add = client.post(
        "/api/skills", json={"skill_name": "Python", "proficiency": "intermediate"}, headers=auth_headers
    )
    assert add.status_code == 201

    listing = client.get("/api/skills", headers=auth_headers)
    assert listing.status_code == 200
    names = [s["skill_name"] for s in listing.json()]
    assert "Python" in names

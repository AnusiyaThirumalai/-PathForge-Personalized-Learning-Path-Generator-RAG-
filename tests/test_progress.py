def test_progress_update_and_list(client, auth_headers):
    update = client.put(
        "/api/progress/update",
        json={"item_type": "project", "item_ref": "Build a Portfolio Site", "status": "completed"},
        headers=auth_headers,
    )
    assert update.status_code == 200

    listing = client.get("/api/progress", headers=auth_headers)
    assert listing.status_code == 200
    refs = [p["item_ref"] for p in listing.json()]
    assert "Build a Portfolio Site" in refs


def test_dashboard_requires_auth(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 401


def test_dashboard_reflects_career_goal(client, auth_headers):
    response = client.get("/api/dashboard", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["career_goal"] == "Machine Learning Engineer"
    assert isinstance(body["missing_skills"], list)
    assert isinstance(body["progress_percentage"], float)

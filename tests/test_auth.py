def test_register_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Alice",
            "email": "alice_auth@example.com",
            "password": "secret123",
            "career_goal": "Data Scientist",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice_auth@example.com"
    assert "hashed_password" not in body


def test_register_duplicate_email_fails(client):
    payload = {"name": "Bob", "email": "dup@example.com", "password": "secret123"}
    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)
    assert first.status_code == 201
    assert second.status_code == 400


def test_login_success_and_failure(client):
    client.post(
        "/api/auth/register",
        json={"name": "Carol", "email": "carol@example.com", "password": "correcthorse"},
    )
    good = client.post(
        "/api/auth/login", json={"email": "carol@example.com", "password": "correcthorse"}
    )
    assert good.status_code == 200
    assert "access_token" in good.json()

    bad = client.post(
        "/api/auth/login", json={"email": "carol@example.com", "password": "wrongpassword"}
    )
    assert bad.status_code == 401


def test_get_me_requires_auth(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_get_me_with_token(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "testuser@example.com"

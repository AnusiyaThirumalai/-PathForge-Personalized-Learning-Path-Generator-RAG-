"""Shared pytest fixtures: isolated in-memory DB + FastAPI TestClient."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_learning_path.db"
os.environ["VECTOR_STORE_BACKEND"] = "local"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test_learning_path.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_learning_path.db"):
        os.remove("test_learning_path.db")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def registered_user(client):
    payload = {
        "name": "Test User",
        "email": "testuser@example.com",
        "password": "testpass123",
        "career_goal": "Machine Learning Engineer",
    }
    client.post("/api/auth/register", json=payload)
    login = client.post(
        "/api/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    token = login.json()["access_token"]
    return {"token": token, "email": payload["email"]}


@pytest.fixture
def auth_headers(registered_user):
    return {"Authorization": f"Bearer {registered_user['token']}"}

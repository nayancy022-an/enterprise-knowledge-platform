
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_current_user
import app.api.v1.auth as auth_api


client = TestClient(app)


def test_register_success(monkeypatch):
    mock_user = SimpleNamespace(
        id=1,
        email="testuser@example.com"
    )

    monkeypatch.setattr(
        auth_api,
        "register_user",
        lambda **kwargs: mock_user
    )

    response = client.post(
        "/auth/register",
        json={
            "email": "testuser@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "testuser@example.com"


def test_register_duplicate_email(monkeypatch):
    monkeypatch.setattr(
        auth_api,
        "register_user",
        lambda **kwargs: None
    )

    response = client.post(
        "/auth/register",
        json={
            "email": "testuser@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered."


def test_login_success(monkeypatch):
    mock_token = {
        "access_token": "test-access-token",
        "token_type": "bearer"
    }

    monkeypatch.setattr(
        auth_api,
        "authenticate_user",
        lambda **kwargs: mock_token
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "testuser@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "test-access-token"
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_credentials(monkeypatch):
    monkeypatch.setattr(
        auth_api,
        "authenticate_user",
        lambda **kwargs: None
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "testuser@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password."


def test_get_current_user_success(monkeypatch):
    mock_user = SimpleNamespace(
        id=1,
        email="testuser@example.com"
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: mock_user
    )

    response = client.get("/auth/me")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["email"] == "testuser@example.com"


def test_get_current_user_without_token():
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required."

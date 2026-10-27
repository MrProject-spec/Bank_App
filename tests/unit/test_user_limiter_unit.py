from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from bank_api.core.security import get_token_user_id
from bank_api.dependencies import get_pool, get_user_service
from bank_api.main import bank_app


@pytest.fixture
def client():
    pool = MagicMock()
    user_service = MagicMock()

    bank_app.dependency_overrides[get_pool] = lambda: pool
    bank_app.dependency_overrides[get_user_service] = lambda: user_service
    bank_app.dependency_overrides[get_token_user_id] = lambda: 1
    try:
        with TestClient(bank_app) as test_client:
            yield test_client, user_service
    finally:
        bank_app.dependency_overrides.clear()


def test_get_me_limit(client):
    test_client, user_service = client
    user_service.get_info.return_value = {
        "user_id": 1,
        "name": "Johg",
        "email": "asdklasdfa@asdadf.skl",
        "role": "user",
    }
    for _ in range(10):
        response = test_client.get("/api/users/me")
        assert response.status_code == 200
        assert response.json() == {
            "user_id": 1,
            "name": "Johg",
            "email": "asdklasdfa@asdadf.skl",
            "role": "user",
        }
    response = test_client.get("/api/users/me")
    assert response.status_code == 429


def test_create_user_limit(client):
    test_client, user_service = client
    user_service.create_user.return_value = None
    for _ in range(5):
        response = test_client.post(
            "/api/auth/register",
            json={
                "name": "John",
                "email": "test@example.com",
                "password": "TestPassword123!",
            },
        )
        assert response.status_code == 200
        assert response.json() == {"message": "User created."}
    response = test_client.post(
        "/api/auth/register",
        json={
            "name": "John",
            "email": "test@example.com",
            "password": "TestPassword123!",
        },
    )
    assert response.status_code == 429


def test_login_limit(client):
    test_client, user_service = client
    user_service.login_auth.return_value = {"user_id": 1}
    for _ in range(3):
        response = test_client.post(
            "/api/auth/login",
            json={"email": "test@example.com", "password": "TestPassword123!"},
        )
        assert response.status_code == 200
        assert response.json() == {"message": "Login successful."}
    response = test_client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "TestPassword123!"},
    )
    assert response.status_code == 429


def test_logout_limit():
    with TestClient(bank_app) as test_client:
        for _ in range(10):
            response = test_client.post("/api/auth/logout")
            assert response.status_code == 200

        response = test_client.post("/api/auth/logout")
        assert response.status_code == 429

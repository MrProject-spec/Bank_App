import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from bank_api.main import bank_app
from bank_api.dependencies import get_pool, get_user_service, user_service
from bank_api.core.security import get_token_user_id
from bank_api.api.error_handler import UserNotFound, InvalidCredentials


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


def test_login_user(client):
    test_client, user_service = client
    user_service.login_auth.return_value = {"user_id": 1}

    response = test_client.post(
            "/api/auth/login",
            json={
                "email": "test@example.com",
                "password": "password123",
            },
        )

    assert response.status_code == 200
    assert response.json() == {"message": "Login successful."}
    assert "jwt_token" in response.headers["set-cookie"]
    user_service.login_auth.assert_called_once()

def test_login_user_return_401(client):
    test_client, user_service = client
    user_service.login_auth.side_effect = InvalidCredentials("Invalid email or password.")

    response = test_client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == 401
    user_service.login_auth.assert_called_once()

def test_create_user(client):
    test_client, user_service = client

    response = test_client.post(
            "/api/auth/register",
            json={
                "name" : "Miiimi",
                "email": "tester@example.com",
                "password": "123456789",
            },
        )

    assert response.status_code == 200
    assert response.json() == {"message": "User created."}
    user_service.create_user.assert_called_once()

def test_user_info_return_200(client):
    test_client, user_service = client
    response = test_client.get("/api/users/me")
    assert response.status_code == 200
    user_service.get_info.assert_called_once()

def test_user_info_user_not_found(client):
    test_client, user_service = client
    user_service.get_info.side_effect = UserNotFound("User not found.")
    response = test_client.get("/api/users/me")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found."
    user_service.get_info.assert_called_once()


def test_user_logout(client):
    test_client, user_service = client
    response = test_client.post("/api/auth/logout")
    assert response.status_code == 200
import pytest
import os
from fastapi.testclient import TestClient

os.environ["REDIS_URL"] = "memory://"

from bank_api.main import bank_app
from bank_api.api.user_routes import CreateUser
from bank_api.dependencies import get_pool,user_service
from bank_api.api.error_handler import EmailAlreadyRegistered
from integration.helpers import set_balance, get_account_id

def test_integrated_account_balance(make_client):
    test_user = make_client(email="test_user@test.com", password="password123")
    set_balance(test_user, 100)
    response = test_user.get("/api/account/balance", params={"account_id": get_account_id(test_user)})
    assert response.status_code == 200, response.text
    assert response.json() == {"balance" : 100}

def test_login_user_without_mock(make_client):
    make_client(email="test_user@test.com", password="password123")     
    client = TestClient(bank_app)
    response = client.post(
            "/api/auth/login",
            json={
                "email": "test_user@test.com",
                "password": "password123",
            },
        )
    assert response.status_code == 200
    assert response.json() == {"message": "Login successful."}
    assert "jwt_token" in response.headers.get("set-cookie", "")

def test_register_duplicate_email_returns_409(make_client):
    make_client(email="test_user@test.com", password="password123")     
    client = TestClient(bank_app)
    response = client.post(
        "/api/auth/register",
        json={
            "name" : "Miiimi",
            "email": "test_user@test.com",
            "password": "123456789",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered."

def test_duplicate_email_in_service_layer_value_error(make_client):
    make_client(email="john@example.com", password="password123")     
    user = CreateUser(name="Miiimi", email="john@example.com", password="123456789")
    pool = get_pool()
    with pytest.raises(EmailAlreadyRegistered, match="Email already registered"):
        with pool.connection() as conn:
            user_service.create_user(conn, user.name, user.email, user.password) 



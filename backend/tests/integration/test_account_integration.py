import os

import pytest
from fastapi.testclient import TestClient

os.environ["REDIS_URL"] = "memory://"

from decimal import Decimal

from bank_api.api.user_routes import CreateUser
from bank_api.core.error_handler import EmailAlreadyRegistered
from bank_api.dependencies import user_service
from bank_api.main import bank_app
from tests.integration.helpers import get_account_id, set_balance


def test_integrated_account_balance(make_client):
    test_user = make_client(email="test_user@test.com", password="password123")
    set_balance(test_user, 100)
    response = test_user.get(
        "/api/account/balance", params={"account_id": get_account_id(test_user)}
    )
    assert response.status_code == 200, response.text
    assert response.json()["balance"] == Decimal(100)


def test_valid_transfer(make_client):
    test_user_one = make_client(email="test_user1@test.com", password="password123")
    test_user_two = make_client(email="test_user2@test.com", password="password123")
    set_balance(test_user_one, 200)
    set_balance(test_user_two, 100)
    response = test_user_one.post(
        "/api/account/transfer",
        json={
            "acc_from": get_account_id(test_user_one),
            "acc_to": get_account_id(test_user_two),
            "transfer_amount": 10,
        },
    )
    assert response.status_code == 200, response.text
    assert test_user_one.get(
        "/api/account/balance", params={"account_id": get_account_id(test_user_one)}
    ).json()["balance"] == Decimal(190)
    assert test_user_two.get(
        "/api/account/balance", params={"account_id": get_account_id(test_user_two)}
    ).json()["balance"] == Decimal(110)


def test_transfer_from_wrong_account(make_client):
    test_user_one = make_client(email="test_user1@test.com", password="password123")
    test_user_two = make_client(email="test_user2@test.com", password="password123")
    set_balance(test_user_one, 200)
    set_balance(test_user_two, 100)
    response = test_user_one.post(
        "/api/account/transfer",
        json={
            "acc_from": get_account_id(test_user_two),
            "acc_to": get_account_id(test_user_one),
            "transfer_amount": 10,
        },
    )
    assert response.status_code == 404, response.text
    assert test_user_one.get(
        "/api/account/balance", params={"account_id": get_account_id(test_user_one)}
    ).json()["balance"] == Decimal(200)
    assert test_user_two.get(
        "/api/account/balance", params={"account_id": get_account_id(test_user_two)}
    ).json()["balance"] == Decimal(100)


def test_login_user_without_mock(make_client):
    make_client(email="test_user@test.com", password="password123")
    client = TestClient(bank_app)
    response = client.post(
        "/api/user/login",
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
        "/api/user/register",
        json={
            "name": "Miiimi",
            "email": "test_user@test.com",
            "password": "123456789",
        },
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered."


def test_duplicate_email_in_service_layer_value_error(make_client, session):
    make_client(email="john@example.com", password="password123")
    user = CreateUser(name="Miiimi", email="john@example.com", password="123456789")
    with (
        pytest.raises(EmailAlreadyRegistered, match="Email already registered"),
    ):
        user_service.create_user(session, user.name, user.email, user.password)

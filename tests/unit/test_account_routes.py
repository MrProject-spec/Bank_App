from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from bank_api.api.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidAmount,
    InvalidTransfere,
)
from bank_api.core.security import get_token_user_id
from bank_api.dependencies import get_account_service, get_pool
from bank_api.main import bank_app


@pytest.fixture
def client():
    pool = MagicMock()
    account_service = MagicMock()

    bank_app.dependency_overrides[get_pool] = lambda: pool
    bank_app.dependency_overrides[get_account_service] = lambda: account_service
    bank_app.dependency_overrides[get_token_user_id] = lambda: 1

    try:
        with TestClient(bank_app) as test_client:
            yield test_client, account_service
    finally:
        bank_app.dependency_overrides.clear()


def test_account_balance_return_200(client):
    test_client, account_service = client
    account_service.get_balance.return_value = 150.75

    response = test_client.get("/api/account/balance", params={"account_id": 1})

    assert response.status_code == 200
    assert response.json() == {"balance": 150.75}
    account_service.get_balance.assert_called_once()


def test_account_balance_return_404(client):
    test_client, account_service = client
    account_service.get_balance.side_effect = AccountNotFound("Account not found.")
    response = test_client.get("/api/account/balance", params={"account_id": 1})
    assert response.status_code == 404
    assert response.json()["detail"] == "Account not found."
    account_service.get_balance.assert_called_once()


def test_account_get_accounts_return_200(client):
    test_client, account_service = client
    account_service.get_accounts.return_value = [
        {
            "account_id": 1,
            "account_name": "Personal",
            "currency": "EUR",
            "balance": "10.00",
        }
    ]
    response = test_client.get("/api/account/accounts")
    assert response.status_code == 200
    account_service.get_accounts.assert_called_once()


def test_account_get_accounts_return_404(client):
    test_client, account_service = client
    account_service.get_accounts.side_effect = AccountNotFound("Accounts not found.")
    response = test_client.get("/api/account/accounts")
    assert response.status_code == 404
    assert response.json()["detail"] == "Accounts not found."
    account_service.get_accounts.assert_called_once()


def test_account_create_return_200(client):
    test_client, account_service = client
    response = test_client.post(
        "/api/accounts/create",
        json={
            "account_name": "Business",
            "currency": "EUR",
        },
    )
    assert response.status_code == 200
    assert response.json() == {"message": "Account created."}
    account_service.create_account.assert_called_once()


def test_account_deposit_return_200(client):
    test_client, account_service = client
    response = test_client.post(
        "/api/accounts/deposit",
        params={"account_id": 1},
        json={"amount_to_deposit": 100},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Deposit successful"}
    account_service.deposit_balance.assert_called_once()


def test_account_deposit_value_error(client):
    test_client, account_service = client
    account_service.deposit_balance.side_effect = InvalidAmount(
        "Deposit amount must be greater than zero"
    )
    response = test_client.post(
        "/api/accounts/deposit",
        params={"account_id": 1},
        json={"amount_to_deposit": 100},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Deposit amount must be greater than zero")
    account_service.deposit_balance.assert_called_once()


def test_account_deposit_less_than_zero(client):
    test_client, account_service = client

    response = test_client.post(
        "/api/accounts/deposit",
        params={"account_id": 1},
        json={"amount_to_deposit": -100},
    )
    assert response.status_code == 422
    account_service.deposit_balance.assert_not_called()


def test_account_deposit_not_found(client):
    test_client, account_service = client
    account_service.deposit_balance.side_effect = AccountNotFound("Account not found.")
    response = test_client.post(
        "/api/accounts/deposit",
        params={"account_id": 1},
        json={"amount_to_deposit": 100},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == ("Account not found.")
    account_service.deposit_balance.assert_called_once()


def test_account_withdraw_return_200(client):
    test_client, account_service = client

    response = test_client.post(
        "/api/accounts/withdraw",
        params={"account_id": 1},
        json={"amount_to_withdraw": 100},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Withdraw successful"}
    account_service.withdraw_balance.assert_called_once()


def test_account_withdraw_value_erro(client):
    test_client, account_service = client
    account_service.withdraw_balance.side_effect = InvalidAmount(
        "Withdraw amount must be greater than zero."
    )
    response = test_client.post(
        "/api/accounts/withdraw",
        params={"account_id": 1},
        json={"amount_to_withdraw": 100},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == ("Withdraw amount must be greater than zero.")
    account_service.withdraw_balance.assert_called_once()


def test_account_withdraw_fail(client):
    test_client, account_service = client
    account_service.withdraw_balance.side_effect = InsufficientFunds(
        "Insufficient funds."
    )
    response = test_client.post(
        "/api/accounts/withdraw",
        params={"account_id": 1},
        json={"amount_to_withdraw": 100},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == ("Insufficient funds.")
    account_service.withdraw_balance.assert_called_once()


def test_account_transfer_return_200(client):
    test_client, account_service = client
    response = test_client.post(
        "/api/accounts/transfer",
        json={
            "acc_from": "1",
            "acc_to": "5",
            "transfer_amount": 100.2,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"message": "Transfer successful."}
    account_service.transfer_from_to.assert_called_once()


def test_account_transfer_value_error(client):
    test_client, account_service = client
    account_service.transfer_from_to.side_effect = InvalidTransfere(
        "Cannot transfer to the same account."
    )
    response = test_client.post(
        "/api/accounts/transfer",
        json={
            "acc_from": "1",
            "acc_to": "1",
            "transfer_amount": 100.2,
        },
    )
    assert response.status_code == 400
    assert response.json()["detail"] == ("Cannot transfer to the same account.")
    account_service.transfer_from_to.assert_called_once()

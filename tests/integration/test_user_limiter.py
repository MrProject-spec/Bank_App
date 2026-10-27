from bank_api.main import bank_app
from integration.helpers import get_account_id, set_balance


def test_balance_req_limit(make_client):
    test_user = make_client()
    set_balance(test_user, 100)
    account_id = get_account_id(test_user)
    for _ in range(10):
        response = test_user.get(
            "/api/account/balance", params={"account_id": account_id}
        )
        assert response.status_code == 200
        assert response.json() == {"balance": 100}
    response = test_user.get("/api/account/balance", params={"account_id": account_id})
    assert response.status_code == 429


def test_get_accounts_req_limit(make_client):
    test_user = make_client()
    set_balance(test_user, 100)
    account_id = get_account_id(test_user)
    bank_app.state.limiter.reset()
    for _ in range(10):
        response = test_user.get(
            "/api/account/accounts", params={"account_id": account_id}
        )
        assert response.status_code == 200
    response = test_user.get("/api/account/accounts", params={"account_id": account_id})
    assert response.status_code == 429


def test_create_account_req_limit(make_client):
    test_user = make_client()
    for _ in range(5):
        response = test_user.post(
            "/api/accounts/create", json={"account_name": "Personal", "currency": "JPY"}
        )
        assert response.status_code == 200
        assert response.json() == {"message": "Account created."}
    response = test_user.post(
        "/api/accounts/create", json={"account_name": "Personal", "currency": "JPY"}
    )
    assert response.status_code == 429


def test_deposit_req_limit(make_client):
    test_user = make_client()
    set_balance(test_user, 100)
    account_id = get_account_id(test_user)
    for _ in range(10):
        response = test_user.post(
            "/api/accounts/deposit",
            params={"account_id": account_id},
            json={"amount_to_deposit": 10},
        )
        assert response.status_code == 200
        assert response.json() == {"message": "Deposit successful"}
    response = test_user.post(
        "/api/accounts/deposit",
        params={"account_id": account_id},
        json={"amount_to_deposit": 10},
    )
    assert response.status_code == 429


def test_withdraw_req_limit(make_client):
    test_user = make_client()
    set_balance(test_user, 100)
    account_id = get_account_id(test_user)
    for _ in range(10):
        response = test_user.post(
            "/api/accounts/withdraw",
            params={"account_id": account_id},
            json={"amount_to_withdraw": 5},
        )
        assert response.status_code == 200
        assert response.json() == {"message": "Withdraw successful"}
    response = test_user.post(
        "/api/accounts/withdraw",
        params={"account_id": account_id},
        json={"amount_to_withdraw": 5},
    )
    assert response.status_code == 429


def test_transfere_req_limit(make_client):
    test_user_one = make_client()
    set_balance(test_user_one, 100)
    account_id_one = get_account_id(test_user_one)
    test_user_two = make_client(email="test@test.com")
    account_id_two = get_account_id(test_user_two)
    for _ in range(10):
        response = test_user_one.post(
            "/api/accounts/transfer",
            json={
                "transfer_amount": 5,
                "acc_from": account_id_one,
                "acc_to": account_id_two,
            },
        )
        assert response.status_code == 200
        assert response.json() == {"message": "Transfer successful."}
    response = test_user_one.post(
        "/api/accounts/transfer",
        json={
            "transfer_amount": 5,
            "acc_from": account_id_one,
            "acc_to": account_id_two,
        },
    )
    assert response.status_code == 429

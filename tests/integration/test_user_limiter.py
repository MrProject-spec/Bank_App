import pytest
from fastapi.testclient import TestClient


from tests.integration.helpers import set_balance, get_account_id


def test_balance_req_limit(make_client):
    test_user = make_client()
    set_balance(test_user, 100)
    account_id = get_account_id(test_user)
    for _ in range(10):
        response = test_user.get("/api/account/balance", params={"account_id": account_id})
        assert response.status_code == 200
        assert response.json() == {"balance" : 100}
    response = test_user.get("/api/account/balance", params={"account_id": account_id})
    assert response.status_code == 429

'''
def test_get_accounts_req_limit(make_client):
    test_user = make_client
    set_balance(test_user, 100)
    for _ in range(10):
        response = test_user.get("/api/account/accounts", params={"account_id": get_account_id(test_user)})
        assert response.status_code == 200
'''    
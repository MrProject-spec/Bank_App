import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from lec_4_api.main import bank_app
from lec_4_api.dependencies import get_pool, get_account_service
from lec_4_api.core.security import get_token_user_id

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

    response = test_client.get('/api/account/balance', params={'account_id': 1})

    assert response.status_code == 200
    assert response.json() == {'balance': 150.75}
    account_service.get_balance.assert_called_once()


def test_account_balance_return_404(client):
    test_client, account_service = client
    account_service.get_balance.side_effect = ValueError('Account not found.')
    response = test_client.get('/api/account/balance', params={'account_id': 1})
    assert response.status_code == 404
    assert response.json()['detail'] == 'Account not found.'
    account_service.get_balance.assert_called_once()



def test_account_get_accounts_return_200(client):
    test_client, account_service = client
    response = test_client.get('/api/account/accounts')
    assert response.status_code == 200
    account_service.get_accounts.assert_called_once()

def test_account_get_accounts_return_404(client):
    test_client, account_service = client
    account_service.get_accounts.side_effect = ValueError('Accounts not found.')
    response = test_client.get('/api/account/accounts')
    assert response.status_code == 404
    assert response.json()['detail'] == 'Accounts not found.'
    account_service.get_accounts.assert_called_once()


def test_account_create_return_200(client):
    test_client, account_service = client
    response = test_client.post('/api/accounts/create', 
                           json={
                                'account_name' : 'Business',
                                'currency': 'EUR',
                           }
                           )
    assert response.status_code == 200
    assert response.json()== {'message': 'Account created.'}
    account_service.create_account.assert_called_once()




def test_account_deposit_return_200(client):
    test_client, account_service = client
    response = test_client.post('/api/accounts/deposit', params={'account_id': 1}, json={'amount_to_deposit' : 100})

    assert response.status_code == 200
    assert response.json() == {'message': 'Deposit successful'}
    account_service.deposit_balance.assert_called_once()

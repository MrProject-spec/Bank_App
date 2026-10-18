import pytest
from fastapi.testclient import TestClient

from lec_4_api.main import bank_app
from lec_4_api.api.user_routes import CreateUser
from lec_4_api.dependencies import get_pool,user_service

def set_balance(client, amount_to_deposit):
    response = client.post('/api/accounts/deposit', params={'account_id': get_account_id(client)}, json={'amount_to_deposit' : amount_to_deposit})
    assert response.status_code == 200, response.text

def get_account_id(client) -> int:
    response = client.get('/api/account/accounts')
    assert response.status_code == 200, response.text
    return response.json()[0]['account_id']

def test_integrated_account_balance(make_client):
    alice = make_client(email="alice@test.com", password="password123")
    set_balance(alice, 100)
    response = alice.get('/api/account/balance', params={'account_id': get_account_id(alice)})
    assert response.status_code == 200, response.text
    assert response.json() == {'balance' : 100}

def test_login_user_without_mock(make_client):
    make_client(email='alice@test.com', password='password123')     
    client = TestClient(bank_app)
    response = client.post(
            '/api/auth/login',
            json={
                'email': 'alice@test.com',
                'password': 'password123',
            },
        )
    assert response.status_code == 200
    assert response.json() == {'message': 'Login successful.'}
    assert 'jwt_token' in response.headers.get('set-cookie', '')

def test_register_duplicate_email_returns_409(make_client):
    make_client(email='alice@test.com', password='password123')     
    client = TestClient(bank_app)
    response = client.post(
        '/api/auth/register',
        json={
            'name' : 'Miiimi',
            'email': 'alice@test.com',
            'password': '123456789',
        },
    )

    assert response.status_code == 409
    assert response.json()['detail'] == 'Email already registered.'

def test_duplicate_email_in_service_layer_value_error(make_client):
    make_client(email='john@example.com', password='password123')     
    user = CreateUser(name='Miiimi', email='john@example.com', password='123456789')
    pool = get_pool()
    with pytest.raises(ValueError, match='Email already registered'):
        with pool.connection() as conn:
            user_service.create_user(conn, user.name, user.email, user.password) 
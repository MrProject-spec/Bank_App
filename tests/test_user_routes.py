import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from lec_4_api.main import bank_app
from lec_4_api.dependencies import get_pool, get_user_service

@pytest.fixture
def client():
    pool = MagicMock()
    user_service = MagicMock()

    bank_app.dependency_overrides[get_pool] = lambda: pool
    bank_app.dependency_overrides[get_user_service] = lambda: user_service  

    try:
        with TestClient(bank_app) as test_client:
            yield test_client, user_service
    finally:
        bank_app.dependency_overrides.clear()



def test_login_user(client):
    test_client, user_service = client
    user_service.login_auth.return_value = {'user_id': 1}

    response = test_client.post(
            '/api/auth/login',
            json={
                'email': 'test@example.com',
                'password': 'password123',
            },
        )

    assert response.status_code == 200
    assert response.json() == {'message': 'Login successful.'}
    assert 'jwt_token' in response.headers['set-cookie']
    user_service.login_auth.assert_called_once()

def test_login_user_without_mock():
    with TestClient(bank_app) as client:
        response = client.post(
            '/api/auth/login',
            json={
                'email': 'user1@example.com',
                'password': 'string123',
            },
        )

    assert response.status_code == 200
    assert response.json() == {'message': 'Login successful.'}
    assert 'jwt_token' in response.headers.get('set-cookie', '')

def test_create_user(client):
    test_client, user_service = client


    response = test_client.post(
            '/api/auth/register',
            json={
                'name' : 'Miiimi',
                'email': 'tester@example.com',
                'password': '123456789',
            },
        )

    assert response.status_code == 200
    assert response.json() == {'message': 'User created.'}
    user_service.create_user.assert_called_once()
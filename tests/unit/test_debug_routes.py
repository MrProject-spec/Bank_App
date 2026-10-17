import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient 


from lec_4_api.dependencies import get_pool, get_user_service
from lec_4_api.core.security import require_admin, get_token_user_id
from lec_4_api.main import bank_app

@pytest.fixture
def client():
    pool = MagicMock()
    user_service = MagicMock()  
    cur = pool.connection.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    cur.fetchall.return_value = [(1, 'Miiimi', 'john@example.com')]

    bank_app.dependency_overrides[get_pool] = lambda: pool
    bank_app.dependency_overrides[require_admin] = lambda: None
    bank_app.dependency_overrides[get_token_user_id] = lambda: 1
    bank_app.dependency_overrides[get_user_service] = lambda: user_service

    try:
        with TestClient(bank_app) as test_client:
            yield test_client, pool, cur, user_service
    finally:
        bank_app.dependency_overrides.clear()

def test_get_tables_valid(client):
    test_client, pool, cur, user_service= client

    r = test_client.get('/api/table_info')

    assert r.status_code == 200
    assert r.json() == [[1, 'Miiimi', 'john@example.com']]   # tuples become JSON lists
    cur.execute.assert_called_once()
    

def test_get_tables_unknown_table_returns_404(client):
    test_client, pool, cur, user_service = client
    r = test_client.get('/api/table_info', params={'info': 'pg_shadow'})
    assert r.status_code == 404
    pool.connection.assert_not_called() 


def test_delete_user_valid(client):
    test_client, pool, cur, user_service = client
    r = test_client.delete('/api/user/deactivate',params={"user_id_to_deactivate": 2})
    assert r.status_code == 204


def test_delete_yourself_error(client):
    test_client, pool, cur, user_service = client
    r = test_client.delete('/api/user/deactivate',params={"user_id_to_deactivate": 1})

    assert r.status_code == 400
    assert r.json()['detail'] == ('You cannot deactivate yourself.' )


def test_delete_value_error(client):
    test_client, pool, cur, user_service = client
    user_service.deactivate_user.side_effect = ValueError('User to deactivate not found.')

    r = test_client.delete('/api/user/deactivate',params={"user_id_to_deactivate": 2})

    assert r.status_code == 404
    assert r.json()['detail'] == ('User to deactivate not found.')

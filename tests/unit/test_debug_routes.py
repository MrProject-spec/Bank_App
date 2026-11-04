from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from redis import RedisError
from sqlalchemy.exc import SQLAlchemyError

from bank_api.api.error_handler import UserNotFound
from bank_api.core.security import get_token_user_id, require_admin
from bank_api.dependencies import (
    get_pool,
    get_redis,
    get_session,
    get_sqlengine,
    get_user_service,
)
from bank_api.main import bank_app


@pytest.fixture
def client():
    pool = MagicMock()
    engine = MagicMock()
    session = MagicMock()
    user_service = MagicMock()
    redis_client = MagicMock()
    cur = pool.connection.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    cur.fetchall.return_value = [(1, "Miiimi", "john@example.com")]

    bank_app.dependency_overrides[get_pool] = lambda: pool
    bank_app.dependency_overrides[get_sqlengine] = lambda: engine
    bank_app.dependency_overrides[get_session] = lambda: session
    bank_app.dependency_overrides[get_redis] = lambda: redis_client
    bank_app.dependency_overrides[require_admin] = lambda: None
    bank_app.dependency_overrides[get_token_user_id] = lambda: 1
    bank_app.dependency_overrides[get_user_service] = lambda: user_service

    try:
        with TestClient(bank_app) as test_client:
            yield test_client, pool, cur, user_service, redis_client, engine, session
    finally:
        bank_app.dependency_overrides.clear()


def test_get_tables_valid(client):
    (
        test_client,
        _,
        _,
        _,
        _,
        _,
        session,
    ) = client
    rows = [{"user_id": 1, "name": "Miiimi", "email": "john@example.com"}]
    session.execute.return_value.mappings.return_value.all.return_value = rows
    r = test_client.get("/api/table_info")
    assert r.status_code == 200
    assert r.json() == rows
    session.execute.assert_called_once()


def test_get_tables_unknown_table_returns_404(client):
    test_client, _, _, _, _, engine, _ = client
    r = test_client.get(
        "/api/table_info", params={"info": "pg_shadow"}
    )  # pg_shadow is name normaly set as testing for POSTGRE bc it can be read only by superusers
    assert r.status_code == 404
    engine.connection.assert_not_called()


def test_delete_user_valid(client):
    test_client, _, _, _, _, _, _ = client
    r = test_client.delete("/api/user/deactivate", params={"user_id_to_deactivate": 2})
    assert r.status_code == 204


def test_delete_yourself_error(client):
    test_client, _, _, _, _, _, _ = client
    r = test_client.delete("/api/user/deactivate", params={"user_id_to_deactivate": 1})
    assert r.status_code == 401
    assert r.json()["detail"] == ("You cannot deactivate yourself.")


def test_delete_value_error(client):
    test_client, _, _, user_service, _, _, _ = client
    user_service.soft_delete_user.side_effect = UserNotFound(
        "User to deactivate not found."
    )

    r = test_client.delete("/api/user/deactivate", params={"user_id_to_deactivate": 2})

    assert r.status_code == 404
    assert r.json()["detail"] == ("User to deactivate not found.")


def test_get_health(client):
    test_client, _, _, _, _, _, _ = client
    r = test_client.get("/db/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "connected"}


def test_get_health_error_unavailable_db(client):
    test_client, _, _, _, _, engine, _ = client
    session = engine.connect.return_value.__enter__.return_value
    session.scalar.side_effect = SQLAlchemyError("Database unavailable")
    r = test_client.get("/db/health")
    assert r.status_code == 503
    assert r.json()["detail"] == {"status": "error", "database": "unavailable"}


def test_health_check_valid(client):
    test_client, _, _, _, _, _, _ = client
    r = test_client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "checks": {"database": "ok", "redis": "ok"}}


def test_health_check_db_error(client):
    test_client, _, _, _, _, engine, _ = client
    conn = engine.connect.return_value.__enter__.return_value
    conn.scalar.side_effect = SQLAlchemyError("Database unavailable")
    r = test_client.get("/health")
    assert r.status_code == 503
    assert r.json()["detail"] == {
        "status": "unavailable",
        "checks": {"database": "error", "redis": "ok"},
    }


def test_health_check_redis_error(client):
    test_client, _, _, _, redis_client, _, _ = client
    redis_client.ping.side_effect = RedisError("Redis unavailable")
    r = test_client.get("/health")
    assert r.status_code == 503
    assert r.json()["detail"] == {
        "status": "unavailable",
        "checks": {"database": "ok", "redis": "error"},
    }

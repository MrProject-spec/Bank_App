import os
from pathlib import Path

from bank_api.db.models import transactions
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

# import every model module so they register on Base.metadata,
# even if the import looks unused
from bank_api.db.models import accounts
from bank_api.db.models import users  # noqa: F401
from bank_api.db.models.base_model import Base

os.environ["REDIS_URL"] = "memory://"
os.environ["DB_NAME"] = "bank_api_test"
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-pytest-only-1234567890")

import pytest
from fastapi.testclient import TestClient

import bank_api as bank_api
from bank_api.main import bank_app

SCHEMA = Path(bank_api.__file__).parent / "db" / "schema.sql"


@pytest.fixture(scope="session", autouse=True)
def app_lifespan():
    with TestClient(bank_app):
        yield


@pytest.fixture(scope="session")
def engine(app_lifespan):
    return bank_app.state.engine


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session
        session.rollback()


@pytest.fixture(scope="session", autouse=True)  # this will automaticaly run
def only_test_database(engine):
    with engine.connect() as conn:
        name = conn.execute(select(func.current_database())).scalar_one()
    assert name.endswith("_test"), f"Refusing to run tests against {name}"


@pytest.fixture(scope="session", autouse=True)
def create_schema(only_test_database, engine):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@pytest.fixture(autouse=True)
def reset_limiter():
    bank_app.state.limiter.reset()
    yield
    bank_app.state.limiter.reset()


@pytest.fixture(autouse=True)
def clean_tables(create_schema, engine):
    with engine.begin() as conn:  # begin() commits on exit
        conn.execute(
            text("TRUNCATE users, accounts, transactions RESTART IDENTITY CASCADE")
        )


@pytest.fixture
def make_client():
    def _make(
        email="alice@test.com",
        password="password123",
        account_name="Personal",
        currency="EUR",
    ):
        client = TestClient(bank_app, base_url="https://testserver")

        r = client.post(
            "/api/user/register",
            json={"name": "AliceTest", "email": email, "password": password},
        )
        assert r.status_code == 200, r.text

        r = client.post("/api/user/login", json={"email": email, "password": password})
        assert r.status_code == 200, r.text

        r = client.post(
            "/api/account/create",
            json={"account_name": account_name, "currency": currency},
        )
        bank_app.state.limiter.reset()
        assert r.status_code == 200, r.text
        return client

    return _make

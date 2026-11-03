import pytest

from integration.helpers import (
    get_user_repo,
    make_account_sqla,
    make_user_sqla,
)

user_repo = get_user_repo()


@pytest.mark.parametrize(
    "password, name, email",
    [
        ("secure-password-123", "John", "john@example.com"),
        ("another-password-456", "Jane", "jane@example.com"),
        ("third-password-789", "Alex", "alex@example.com"),
    ],
)
def test_get_user_info_valid(password, name, email, session):
    user_id = make_user_sqla(session, password, name, email)
    make_account_sqla(session, user_id)
    r = user_repo.get_user_info(session, user_id)
    assert r == {
        "user_id": user_id,
        "name": name,
        "email": email,
        "role": "user",
    }


def test_get_login_r_none(pool):
    with pool.connection() as conn:
        r = user_repo.get_login(conn, "fill.er@test.com")
    assert r == None


def test_get_role_valid(pool, session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    with pool.connection() as conn: 
        r = user_repo.get_role(conn, user_id)
    assert r["role"] == "user"


def test_deactivate_user_valid(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    r = user_repo.soft_delete_user(user_id, session)
    assert r is True


def test_update_login(pool, session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    with pool.connection() as conn:
        r = user_repo.update_login(conn, user_id, "placeholder-hash")
    assert r == None

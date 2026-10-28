import pytest

from bank_api.dependencies import get_pool
from integration.helpers import get_user_repo, make_account, make_user

user_repo = get_user_repo()

@pytest.mark.parametrize(
    "password, name, email",
    [
        ("secure-password-123", "John", "john@example.com"),
        ("another-password-456", "Jane", "jane@example.com"),
        ("third-password-789", "Alex", "alex@example.com"),
    ],       
)

def test_get_user_info_valid(password, name, email):
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, password, name, email)
        make_account(conn, user_id)
        r = user_repo.get_user_info(conn, user_id)
    assert r == {
        "user_id": user_id,
        "name": name,
        "email": email,
        "role": "user",
    }


def test_get_login_r_none():
    pool = get_pool()
    with pool.connection() as conn:
        r = user_repo.get_login(conn, "fill.er@test.com")
    assert r == None


def test_get_role_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        r = user_repo.get_role(conn, user_id)
    assert r["role"] == "user"


def test_deactivate_user_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        r = user_repo.deactivate_user(user_id, conn)
    assert r == True


def test_update_login():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        r = user_repo.update_login(conn, user_id, "placeholder-hash")
    assert r == None

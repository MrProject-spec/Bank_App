import pytest
from decimal import Decimal

from lec_4_api.dependencies import get_pool 
from lec_4_api.repositories.account_repository import AccountRepository, AccountNotFound, WithdrawFail
from lec_4_api.repositories.users_repository import UserRepository

user_repo = UserRepository()
account_repo = AccountRepository()

def _make_user(conn, hashed_password, name, email) -> int:
    user_repo.create_user(conn, hashed_password, name, email)
    return conn.execute('SELECT user_id FROM users WHERE email = %s', (email,)).fetchone()[0]

def _make_account(conn, user_id, currency = 'EUR') -> int:
    account_repo.create_account(conn, 'Personal', currency, user_id)
    return conn.execute('SELECT max(account_id) FROM accounts WHERE user_id = %s', (user_id,)).fetchone()[0]

def test_get_user_info_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = _make_user(conn, 'placeholder-hash', 'filler', 'filler@test.com' )
        account_id = _make_account(conn, user_id)  
        r = user_repo.get_user_info(conn, account_id)
    assert r == {'user_id': 1, 'name': 'filler', 'email': 'filler@test.com', 'role': 'user'}

def test_get_login_r_none():
    pool = get_pool()
    with pool.connection() as conn:
        r = user_repo.get_login(conn, 'fill.er@test.com')
    assert r== None

def test_get_role_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = _make_user(conn, 'placeholder-hash', 'filler', 'filler@test.com' )
        account_id = _make_account(conn, user_id)  
        r = user_repo.get_role(conn,account_id)
    assert r['role']  == 'user'

    
def test_deactivate_user_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = _make_user(conn, 'placeholder-hash', 'filler', 'filler@test.com' ) 
        r = user_repo.deactivate_user(user_id, conn)
    assert r == True


    
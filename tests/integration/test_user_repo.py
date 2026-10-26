import pytest
from decimal import Decimal

from bank_api.dependencies import get_pool 
from integration.helpers import make_account, make_user, get_user_repo

user_repo = get_user_repo()


def test_get_user_info_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com" )
        account_id = make_account(conn, user_id)  
        r = user_repo.get_user_info(conn, account_id)
    assert r == {"user_id": 1, "name": "filler", "email": "filler@test.com", "role": "user"}

def test_get_login_r_none():
    pool = get_pool()
    with pool.connection() as conn:
        r = user_repo.get_login(conn, "fill.er@test.com")
    assert r== None

def test_get_role_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com" )
        account_id = make_account(conn, user_id)  
        r = user_repo.get_role(conn,account_id)
    assert r["role"]  == "user"

    
def test_deactivate_user_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com" ) 
        r = user_repo.deactivate_user(user_id, conn)
    assert r == True

def test_update_login():
    pool = get_pool()
    with pool.connection() as conn:
            user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com" ) 
            r = user_repo.update_login(conn, user_id, "placeholder-hash")  
    assert r == None
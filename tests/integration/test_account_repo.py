import pytest
from decimal import Decimal

from lec_4_api.dependencies import get_pool 
from lec_4_api.repositories.account_repository import AccountRepository, AccountNotFound, WithdrawFail
from lec_4_api.repositories.users_repository import UserRepository

user_repo = UserRepository()
account_repo = AccountRepository()


def make_user(conn, hashed_password, name, email) -> int:
    user_repo.create_user(conn, hashed_password, name, email)
    return conn.execute('SELECT user_id FROM users WHERE email = %s', (email,)).fetchone()[0]

def make_account(conn, user_id) -> int:
    account_repo.create_account(conn, 'Personal', 'EUR', user_id)
    return conn.execute('SELECT max(account_id) FROM accounts WHERE user_id = %s', (user_id,)).fetchone()[0]


def test_deposit_balance_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, 'filler', 'filler@test.com', 'placeholder-hash')
        account_id = make_account(conn, user_id)  
        account_repo.deposit_balance(conn, account_id, Decimal('10'), user_id)
        balance = conn.execute('SELECT balance FROM accounts WHERE account_id = %s', (1,)).fetchone()[0]
    assert balance == Decimal('10')


def test_deposit_balance_acc_not_found():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, 'filler', 'filler@test.com', 'placeholder-hash')
        with pytest.raises(AccountNotFound, match='Account not found.'):
            account_repo.deposit_balance(conn, 12, Decimal('10'), user_id)


def test_withdraw_balance_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, 'filler', 'filler@test.com', 'placeholder-hash')
        account_id = make_account(conn, user_id)  
        account_repo.deposit_balance(conn, account_id, Decimal('10'), user_id)
        account_repo.withdraw_balance(conn, account_id, Decimal('5'), user_id)
        
        balance = conn.execute('SELECT balance FROM accounts WHERE account_id = %s', (1,)).fetchone()[0]
    assert balance == Decimal('5.0')

def test_withdraw_failed_execute():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, 'filler', 'filler@test.com', 'placeholder-hash')
        account_id = make_account(conn, user_id)  
        account_repo.deposit_balance(conn, account_id, Decimal('10'), user_id)
        with pytest.raises(WithdrawFail, match='Withdraw Fail to execute.'):
            account_repo.withdraw_balance(conn, 12, Decimal('100'), user_id)



import pytest
from decimal import Decimal

from lec_4_api.dependencies import get_pool 
from lec_4_api.repositories.account_repository import AccountRepository
from lec_4_api.repositories.users_repository import UserRepository


from argon2 import PasswordHasher

@pytest.fixture
def c_user():
    ph = PasswordHasher()
    hashed_password = ph.hash('TesterPassword12') 
    pers = {'name' : 'alice', 'email' : 'text@email.com', 'hashed_password' : hashed_password}
    return pers

user_repo = UserRepository()
account_repo = AccountRepository()


def test_deposit_balance_valid(c_user):
    pool = get_pool()
    per = c_user
    with pool.connection() as conn:
        user_repo.create_user(conn, per['hashed_password'], per['name'], per['email'])
        account_repo.create_account(conn, 'Personal', 'EUR', 1)
        account_repo.deposit_balance(conn, 1, 10, 1)
        balance = conn.execute('SELECT balance FROM accounts WHERE account_id = %s', (1,)).fetchone()[0]

    assert balance == Decimal('10')
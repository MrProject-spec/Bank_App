from decimal import Decimal

import pytest

from bank_api.api.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidTransfere,
)
from bank_api.dependencies import get_pool
from bank_api.repositories.account_repository import AccountRepository
from bank_api.repositories.users_repository import UserRepository
from integration.helpers import make_user, make_account

user_repo = UserRepository()
account_repo = AccountRepository()


def _make_user(conn, hashed_password, name, email) -> int:
    user_repo.create_user(conn, hashed_password, name, email)
    return conn.execute(
        "SELECT user_id FROM users WHERE email = %s", (email,)
    ).fetchone()[0]


def _make_account(conn, user_id, currency="EUR") -> int:
    account_repo.create_account(conn, "Personal", currency, user_id)
    return conn.execute(
        "SELECT max(account_id) FROM accounts WHERE user_id = %s", (user_id,)
    ).fetchone()[0]


def test_deposit_balance_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        account_id = make_account(conn, user_id)
        account_repo.deposit_balance(conn, account_id, Decimal(10), user_id)
        row = conn.execute(
            "SELECT balance FROM accounts WHERE account_id = %s", (account_id,)
        ).fetchone()
        assert row is not None
        balance = row[0]
    assert balance == Decimal(10)


def test_deposit_balance_acc_not_found():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        with pytest.raises(AccountNotFound, match="Account not found."):
            account_repo.deposit_balance(conn, 12, Decimal(10), user_id)


def test_withdraw_balance_valid():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        account_id = make_account(conn, user_id)
        account_repo.deposit_balance(conn, account_id, Decimal(10), user_id)
        account_repo.withdraw_balance(conn, account_id, Decimal(5), user_id)

        row = conn.execute(
            "SELECT balance FROM accounts WHERE account_id = %s", (account_id,)
        ).fetchone()
        assert row is not None
        balance = row[0]
    assert balance == Decimal("5.0")


def test_withdraw_failed_execute_account_not_found():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        account_id = make_account(conn, user_id)
        account_repo.deposit_balance(conn, account_id, Decimal(10), user_id)
        with pytest.raises(AccountNotFound, match="Account not found."):
            account_repo.withdraw_balance(conn, 12, Decimal(100), user_id)


def test_withdraw_failed_execute_insufficient_funds():
    pool = get_pool()
    with pool.connection() as conn:
        user_id = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        account_id = make_account(conn, user_id)
        account_repo.deposit_balance(conn, account_id, Decimal(10), user_id)
        with pytest.raises(InsufficientFunds, match="Insufficient funds."):
            account_repo.withdraw_balance(conn, user_id, Decimal(100), user_id)


def test_transfer_from_to_valit():
    pool = get_pool()
    with pool.connection() as conn:
        user_id_first = make_user(
            conn, "placeholder-hash", "filler", "filler@test.com"
        )
        user_id_second = make_user(
            conn, "placeholder-hash", "filler2", "filler2@test.com"
        )
        account_id_first = make_account(conn, user_id_first)
        account_id_second = make_account(conn, user_id_second)
        account_repo.deposit_balance(conn, account_id_first, Decimal(10), user_id_first)
        account_repo.transfer_from_to(
            conn, 5, account_id_first, account_id_second, user_id_first
        )
        row = conn.execute(
            "SELECT balance FROM accounts WHERE account_id = %s", (account_id_second,)
        ).fetchone()
        assert row is not None
        balance_of_second = row[0]
    assert balance_of_second == 5.0


def test_transfer_from_to_acc_not_found():
    pool = get_pool()
    with pool.connection() as conn:
        user_id_first = make_user(
            conn, "placeholder-hash", "filler", "filler@test.com"
        )
        account_id_first = make_account(conn, user_id_first)
        account_repo.deposit_balance(conn, account_id_first, Decimal(10), user_id_first)
        with pytest.raises(AccountNotFound, match="One or both accounts do not exist."):
            account_repo.transfer_from_to(
                conn, 5, account_id_first, 2, user_id_first
            )


def test_transfer_from_to_differenct_curr():
    pool = get_pool()
    with pool.connection() as conn:
        user_id_first = make_user(
            conn, "placeholder-hash", "filler", "filler@test.com"
        )
        user_id_second = make_user(
            conn, "placeholder-hash", "filler2", "filler2@test.com"
        )
        account_id_first = make_account(conn, user_id_first)
        account_id_second = make_account(conn, user_id_second, "JPY")
        account_repo.deposit_balance(conn, account_id_first, Decimal(10), user_id_first)
        with pytest.raises(
            InvalidTransfere, match="Cannot transfer between different currencies."
        ):
            account_repo.transfer_from_to(
                conn, 5, account_id_first, account_id_second, user_id_first
            )


def test_transfer_from_to_insuficient_funs():
    pool = get_pool()
    with pool.connection() as conn:
        user_id_first = make_user(
            conn, "placeholder-hash", "filler", "filler@test.com"
        )
        user_id_second = make_user(
            conn, "placeholder-hash", "filler2", "filler2@test.com"
        )
        account_id_first = make_account(conn, user_id_first)
        account_id_second = make_account(conn, user_id_second)
        account_repo.deposit_balance(conn, account_id_first, Decimal(10), user_id_first)
        with pytest.raises(InsufficientFunds, match="Insufficient funds."):
            account_repo.transfer_from_to(
                conn, 15, account_id_first, account_id_second, user_id_first
            )

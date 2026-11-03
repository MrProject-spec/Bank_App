from decimal import Decimal

import pytest
from sqlalchemy import select

from bank_api.api.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidTransfere,
)
from bank_api.db.models.accounts import AccountsDB
from bank_api.repositories.account_repository import AccountRepository
from bank_api.repositories.users_repository import UserRepository
from integration.helpers import (
    make_account,
    make_account_sqla,
    make_user,
    make_user_sqla,
)

user_repo = UserRepository()
account_repo = AccountRepository()

def test_deposit_balance_valid(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    account_id = make_account_sqla(session, user_id)
    account_repo.deposit_balance(session, account_id, Decimal(10), user_id)
    balance = session.execute(
        select(AccountsDB.balance).where(AccountsDB.account_id == account_id)
    ).scalar_one_or_none()
    assert balance is not None
    assert balance == Decimal(10)

def test_deposit_balance_acc_not_found(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    with pytest.raises(AccountNotFound, match="Account not found."):
        account_repo.deposit_balance(session, 12, Decimal(10), user_id)


def test_withdraw_balance_valid(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    account_id = make_account_sqla(session, user_id)
    account_repo.deposit_balance(session, account_id, Decimal(10), user_id)
    account_repo.withdraw_balance(session, account_id, Decimal(5), user_id)
    balance = session.execute(
        select(AccountsDB.balance).where(AccountsDB.account_id == account_id)
    ).scalar_one_or_none()
    assert balance is not None
    assert balance == Decimal("5.0")


def test_withdraw_failed_execute_account_not_found(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    account_id = make_account_sqla(session, user_id)
    account_repo.deposit_balance(session, account_id, Decimal(10), user_id)
    with pytest.raises(AccountNotFound, match="Account not found."):
        account_repo.withdraw_balance(session, 12, Decimal(100), user_id)


def test_withdraw_failed_execute_insufficient_funds(session):
    user_id = make_user_sqla(session, "placeholder-hash", "filler", "filler@test.com")
    account_id = make_account_sqla(session, user_id)
    account_repo.deposit_balance(session, account_id, Decimal(10), user_id)
    with pytest.raises(InsufficientFunds, match="Insufficient funds."):
        account_repo.withdraw_balance(session, user_id, Decimal(100), user_id)


def test_transfer_from_to_valit(pool):
    with pool.connection() as conn:
        user_id_first = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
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


def test_transfer_from_to_acc_not_found(pool):
    with pool.connection() as conn:
        user_id_first = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
        account_id_first = make_account(conn, user_id_first)
        account_repo.deposit_balance(conn, account_id_first, Decimal(10), user_id_first)
        with pytest.raises(AccountNotFound, match="One or both accounts do not exist."):
            account_repo.transfer_from_to(conn, 5, account_id_first, 2, user_id_first)


def test_transfer_from_to_differenct_curr(pool):
    with pool.connection() as conn:
        user_id_first = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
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


def test_transfer_from_to_insuficient_funs(pool):
    with pool.connection() as conn:
        user_id_first = make_user(conn, "placeholder-hash", "filler", "filler@test.com")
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

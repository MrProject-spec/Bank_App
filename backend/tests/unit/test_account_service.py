from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from bank_api.core.error_handler import AccountNotFound, InvalidAmount, InvalidTransfere
from bank_api.services.account_services import AccountServices


def test_get_balance_return_row():
    account_repo = MagicMock()
    session = MagicMock()
    account_repo.get_balance_for_user.return_value = {"balance": Decimal("50.00")}
    service = AccountServices(account_repo)
    result = service.get_balance(session, 1, 1)
    assert result == Decimal("50.00")


def test_get_balance_value_error():
    account_repo = MagicMock()
    session = MagicMock()
    account_repo.get_balance_for_user.return_value = None
    service = AccountServices(account_repo)
    with pytest.raises(AccountNotFound, match="Account not found."):
        service.get_balance(session, 1, 20)


def test_get_deposite_return_value_error():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(InvalidAmount, match="Deposit amount must be greater than zero"):
        service.deposit_balance(session, 1, Decimal(-50), 1)


def test_withdraw_balance_valid():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    result = service.withdraw_balance(session, 1, Decimal(10), 1)
    assert result == None


def test_withdraw_return_value_error():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(
        InvalidAmount, match="Withdraw amount must be greater than zero."
    ):
        service.withdraw_balance(session, 1, Decimal(-50), 1)


def test_transfer_from_to_valit():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    result = service.transfer_from_to(session, Decimal(10), 10, 1, 1)
    assert result == None


def test_transfer_from_same_account_error():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(InvalidTransfere, match="Cannot transfer to the same account."):
        service.transfer_from_to(session, Decimal(10), 1, 1, 1)


def test_transfer_from_tp_negatice_error():
    account_repo = MagicMock()
    session = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(
        InvalidAmount, match="Transfer amount must be greater than zero."
    ):
        service.transfer_from_to(session, Decimal(-10), 10, 1, 1)

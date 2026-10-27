from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from bank_api.api.error_handler import AccountNotFound, InvalidAmount, InvalidTransfere
from bank_api.services.account_services import AccountServices


def test_get_balance_return_row():
    account_repo = MagicMock()
    account_repo.get_balance_for_user.return_value = {"balance": Decimal("50.00")}
    service = AccountServices(account_repo)
    result = service.get_balance(None, 1, 1)
    assert result == Decimal("50.00")


def test_get_balance_value_error():
    account_repo = MagicMock()
    account_repo.get_balance_for_user.return_value = None
    service = AccountServices(account_repo)
    with pytest.raises(AccountNotFound, match="Account not found."):
        service.get_balance(None, 1, 20)


def test_get_account_value_error():
    account_repo = MagicMock()
    account_repo.get_accounts.return_value = None
    service = AccountServices(account_repo)
    with pytest.raises(AccountNotFound, match="Accounts not found."):
        service.get_accounts(None, 1)


def test_get_deposite_return_value_error():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(InvalidAmount, match="Deposit amount must be greater than zero"):
        service.deposit_balance(None, 1, -50, 1)


def test_withdraw_balance_valid():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    result = service.withdraw_balance(None, 1, 10, 1)
    assert result == None


def test_withdraw_return_value_error():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(
        InvalidAmount, match="Withdraw amount must be greater than zero."
    ):
        service.withdraw_balance(None, 1, -50, 1)


def test_transfer_from_to_valit():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    result = service.transfer_from_to(None, 10, 10, 1, 1)
    assert result == None


def test_transfer_from_same_account_error():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(InvalidTransfere, match="Cannot transfer to the same account."):
        service.transfer_from_to(None, 10, 1, 1, 1)


def test_transfer_from_tp_negatice_error():
    account_repo = MagicMock()
    service = AccountServices(account_repo)
    with pytest.raises(
        InvalidAmount, match="Transfer amount must be greater than zero."
    ):
        service.transfer_from_to(None, -10, 10, 1, 1)

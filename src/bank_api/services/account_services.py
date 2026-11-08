import logging
from collections.abc import Sequence
from decimal import Decimal

from sqlalchemy import RowMapping
from sqlalchemy.orm import Session

from bank_api.core.error_handler import (
    AccountNotFound,
    InvalidAmount,
    InvalidTransfere,
)
from bank_api.repositories.account_repository import AccountRepository

# Defining logger for tracing logs into modules
logger = logging.getLogger(__name__)


class AccountServices:
    def __init__(self, account_repo: AccountRepository) -> None:
        self.account_repo = account_repo

    def get_balance(
        self, session: Session, account_id: int, authenticated_user_id: int
    ) -> Decimal:
        row = self.account_repo.get_balance_for_user(
            session, account_id, authenticated_user_id
        )
        if row is None:
            logger.warning("Account not found for account_id=%s", account_id)
            raise AccountNotFound("Account not found.")
        return row["balance"]

    def get_accounts(
        self, session: Session, authenticated_user_id: int
    ) -> Sequence[RowMapping]:
        return self.account_repo.get_accounts(session, authenticated_user_id)

    def create_account(
        self,
        session: Session,
        account_account_name: str,
        account_currency: str,
        authenticated_user_id: int,
    ) -> None:
        self.account_repo.create_account(
            session, account_account_name, account_currency, authenticated_user_id
        )
        session.commit()

    def deposit_balance(
        self,
        session: Session,
        account_id: int,
        amount_to_deposit: Decimal,
        authenticated_user_id: int,
    ) -> None:
        if amount_to_deposit <= 0:
            logger.info(
                "Invalid deposit amount=%s for account_id=%s",
                amount_to_deposit,
                account_id,
            )
            raise InvalidAmount("Deposit amount must be greater than zero")
        self.account_repo.deposit_balance(
            session, account_id, amount_to_deposit, authenticated_user_id
        )
        session.commit()

    def withdraw_balance(
        self,
        session: Session,
        account_id: int,
        amount_to_withdraw: Decimal,
        authenticated_user_id: int,
    ) -> None:
        if amount_to_withdraw <= 0:
            logger.info(
                "Invalid withdrawal amount=%s for account_id=%s",
                amount_to_withdraw,
                account_id,
            )
            raise InvalidAmount("Withdraw amount must be greater than zero.")
        self.account_repo.withdraw_balance(
            session, account_id, amount_to_withdraw, authenticated_user_id
        )
        session.commit()

    def transfer_from_to(
        self,
        session: Session,
        transfer_amount: Decimal,
        transfer_acc_from: int,
        transfer_acc_to: int,
        authenticated_user_id: int,
    ) -> None:
        if transfer_acc_from == transfer_acc_to:
            logger.info("Transfere attempt between same account=%s", transfer_acc_from)
            raise InvalidTransfere("Cannot transfer to the same account.")
        if transfer_amount <= 0:
            logger.info(
                "Invalid transfere amount=%s for account_id=%s",
                transfer_amount,
                transfer_acc_from,
            )
            raise InvalidAmount("Transfer amount must be greater than zero.")
        self.account_repo.transfer_from_to(
            session,
            transfer_amount,
            transfer_acc_from,
            transfer_acc_to,
            authenticated_user_id,
        )
        session.commit()

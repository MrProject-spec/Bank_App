import logging
from collections.abc import Sequence

from sqlalchemy import RowMapping, insert, select, update

from bank_api.core.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidTransfere,
    WrongRequest,
)
from bank_api.db.models.accounts import AccountsDB
from bank_api.db.models.transactions import TransactionDB

logger = logging.getLogger(__name__)


class AccountRepository:
    def get_balance_for_user(
        self, session, account_id, authenticated_user_id
    ) -> dict | None:
        stmt = select(AccountsDB.balance).where(
            AccountsDB.account_id == account_id,
            AccountsDB.user_id == authenticated_user_id,
        )
        return session.execute(stmt).mappings().one_or_none()

    def get_accounts(self, session, authenticated_user_id) -> Sequence[RowMapping]:
        stmt = select(
            AccountsDB.account_id,
            AccountsDB.account_name,
            AccountsDB.currency,
            AccountsDB.balance,
        ).where(AccountsDB.user_id == authenticated_user_id)
        return session.execute(stmt).mappings().all()

    def create_account(
        self, session, account_name, account_currency, authenticated_user_id
    ) -> None:
        stmt = insert(AccountsDB).values(
            user_id=authenticated_user_id,
            account_name=account_name,
            currency=account_currency,
        )
        session.execute(stmt)

    def deposit_balance(
        self, session, account_id, amount_to_deposit, authenticated_user_id
    ) -> None:
        stmt = (
            update(AccountsDB)
            .where(
                AccountsDB.account_id == account_id,
                AccountsDB.user_id == authenticated_user_id,
            )
            .values(balance=AccountsDB.balance + amount_to_deposit)
        )
        result = session.execute(stmt)

        if result.rowcount == 0:
            logger.warning(
                "Account not found (deposit_balance) for account_id=%s", account_id
            )
            raise AccountNotFound("Account not found.")
        stmtt = insert(TransactionDB).values(
            from_account=None,
            to_account=account_id,
            transaction_type="deposit",
            amount=amount_to_deposit,
        )
        session.execute(stmtt)

    def withdraw_balance(
        self, session, account_id, amount_to_withdraw, authenticated_user_id
    ) -> None:
        stmt = (
            update(AccountsDB)
            .where(
                AccountsDB.account_id == account_id,
                AccountsDB.user_id == authenticated_user_id,
                AccountsDB.balance >= amount_to_withdraw,
            )
            .values(balance=AccountsDB.balance - amount_to_withdraw)
        )
        result = session.execute(stmt)
        if result.rowcount == 0:
            exists = session.execute(
                select(AccountsDB.account_id).where(
                    AccountsDB.account_id == account_id,
                    AccountsDB.user_id == authenticated_user_id,
                )
            ).first()
            if exists is None:
                logger.warning(
                    "Account not found (withdraw_balance) for account_id=%s", account_id
                )
                raise AccountNotFound("Account not found.")
            logger.info("Account account_id=%s has inssuficient funds", account_id)
            raise InsufficientFunds("Insufficient funds.")

        stmtt = insert(TransactionDB).values(
            from_account=account_id,
            to_account=None,
            transaction_type="withdrawal",
            amount=amount_to_withdraw,
        )
        session.execute(stmtt)

    def transfer_from_to(
        self,
        session,
        transfer_amount,
        transfer_acc_from,
        transfer_acc_to,
        authenticated_user_id,
    ) -> None:

        accounts = session.execute(
            select(
                AccountsDB.account_id,
                AccountsDB.balance,
                AccountsDB.user_id,
                AccountsDB.currency,
            )
            .where(AccountsDB.account_id.in_([transfer_acc_from, transfer_acc_to]))
            .order_by(AccountsDB.account_id)
            .with_for_update()
        ).all()

        if len(accounts) != 2:
            logger.warning(
                "Account not found (transfer_from_to) for account_id=%s",
                transfer_acc_from,
            )
            raise AccountNotFound("One or both accounts do not exist.")

        if accounts[0].currency != accounts[1].currency:
            logger.info(
                "Transfere attempt between different currencies for account_id=%s and account=%s",
                transfer_acc_from,
                transfer_acc_to,
            )
            raise InvalidTransfere("Cannot transfer between different currencies.")

        check = {row.account_id: row for row in accounts}
        source = check.get(transfer_acc_from)

        if source is None or source.user_id != authenticated_user_id:
            logger.warning(
                "Attempt to transfere amount from not own account to account_id=%s",
                transfer_acc_to,
            )
            raise WrongRequest("Bad request.")

        result = session.execute(
            update(AccountsDB)
            .where(
                AccountsDB.account_id == transfer_acc_from,
                AccountsDB.balance >= transfer_amount,
                AccountsDB.user_id == authenticated_user_id,
            )
            .values(balance=AccountsDB.balance - transfer_amount)
        )

        if result.rowcount != 1:
            logger.info(
                "Account account_id=%s has inssuficient funds to tranfere amount",
                transfer_acc_from,
            )
            raise InsufficientFunds("Insufficient funds.")

        session.execute(
            update(AccountsDB)
            .where(AccountsDB.account_id == transfer_acc_to)
            .values(balance=AccountsDB.balance + transfer_amount)
        )
        stmtt = insert(TransactionDB).values(
            from_account=transfer_acc_from,
            to_account=transfer_acc_to,
            transaction_type="transfer",
            amount=transfer_amount,
        )

        session.execute(stmtt)

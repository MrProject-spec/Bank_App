from psycopg.rows import dict_row
from sqlalchemy import insert, select, update

from bank_api.api.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidTransfere,
)
from bank_api.db.models.accounts import AccountsDB
from bank_api.db.models.transactions import TransactionDB


class AccountRepository:
    def get_balance_for_user(self, conn, account_id, authenticated_user_id):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT balance
                FROM accounts
                WHERE account_id = %s
                    AND user_id = %s
                """,
                (account_id, authenticated_user_id),
            )
            return cur.fetchone()

    def get_accounts(self, conn, authenticated_user_id):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT account_id, account_name, currency, balance
                FROM accounts
                WHERE user_id = %s
                """,
                (authenticated_user_id,),
            )
            return cur.fetchall()

    def create_account(
        self, conn, account_account_name, account_currency, authenticated_user_id
    ):
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO accounts (user_id, account_name, currency)
                VALUES (%s, %s, %s)
                """,
                (authenticated_user_id, account_account_name, account_currency),
            )

    def deposit_balance(
        self, session, account_id, amount_to_deposit, authenticated_user_id
    ) -> None:
        stmt = (
            update(AccountsDB)
            .where(AccountsDB.account_id == account_id, AccountsDB.user_id == authenticated_user_id)
            .values(balance = AccountsDB.balance + amount_to_deposit)
        )
        result = session.execute(stmt)
        
        if result.rowcount == 0:
            raise AccountNotFound("Account not found.")
        stmtt = (
            insert(TransactionDB)
            .values(from_account= None, to_account= account_id, transaction_type="deposit", amount = amount_to_deposit)
        )
        session.execute(stmtt)
        


    def withdraw_balance(
        self, session, account_id, amount_to_withdraw, authenticated_user_id
    ) -> None:
        stmt = (
            update(AccountsDB)
            .where(AccountsDB.account_id == account_id, AccountsDB.user_id == authenticated_user_id, AccountsDB.balance >= amount_to_withdraw)
            .values(balance = AccountsDB.balance - amount_to_withdraw)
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
                raise AccountNotFound("Account not found.")
            raise InsufficientFunds("Insufficient funds.")

        stmtt = (
            insert(TransactionDB)
            .values(from_account= account_id, to_account= None, transaction_type="withdrawal", amount = amount_to_withdraw)    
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
                AccountsDB.currency
                )
            .where(AccountsDB.account_id.in_([transfer_acc_from, transfer_acc_to]))
            .order_by(AccountsDB.account_id)
            .with_for_update()
        ).all()

   
        if len(accounts) != 2:
            raise AccountNotFound("One or both accounts do not exist.")

        
        if accounts[0].currency != accounts[1].currency:
            raise InvalidTransfere("Cannot transfer between different currencies.")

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
            raise InsufficientFunds("Insufficient funds.")

        session.execute(
            update(AccountsDB)
            .where(AccountsDB.account_id == transfer_acc_to)
            .values(balance=AccountsDB.balance + transfer_amount)
        )
        stmtt = (
            insert(TransactionDB)
            .values(from_account= transfer_acc_from, to_account= transfer_acc_to, transaction_type="transfer", amount = transfer_amount)    
        )
        
        session.execute(stmtt)
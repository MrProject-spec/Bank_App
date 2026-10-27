from psycopg.rows import dict_row

from bank_api.api.error_handler import (
    AccountNotFound,
    InsufficientFunds,
    InvalidTransfere,
)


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
        self, conn, account_id, amount_to_deposit, authenticated_user_id
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                """
                    UPDATE accounts
                    SET balance = balance + %s
                    WHERE account_id =  %s
                        AND user_id = %s
                    """,
                (amount_to_deposit, account_id, authenticated_user_id),
            )
            if cur.rowcount == 0:
                raise AccountNotFound("Account not found.")
            cur.execute(
                """
                    INSERT INTO transactions (from_account, to_account, transaction_type, amount)
                    VALUES (NULL, %s, 'deposit', %s)
                    """,
                (account_id, amount_to_deposit),
            )

    def withdraw_balance(
        self, conn, account_id, amount_to_withdraw, authenticated_user_id
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                """
                    UPDATE accounts
                    SET balance = balance - %s
                    WHERE account_id =  %s
                        AND user_id = %s
                        AND balance >= %s
                    """,
                (
                    amount_to_withdraw,
                    account_id,
                    authenticated_user_id,
                    amount_to_withdraw,
                ),
            )
            if cur.rowcount == 0:
                cur.execute(
                    "SELECT 1 FROM accounts WHERE account_id = %s AND user_id = %s",
                    (account_id, authenticated_user_id),
                )
                if cur.fetchone() is None:
                    raise AccountNotFound("Account not found.")
                raise InsufficientFunds("Insufficient funds.")
            cur.execute(
                """
                    INSERT INTO transactions (from_account, to_account, transaction_type, amount)
                    VALUES (%s, NULL, 'withdrawal', %s)
                    """,
                (account_id, amount_to_withdraw),
            )

    def transfer_from_to(
        self,
        conn,
        transfer_amount,
        transfer_acc_from,
        transfer_acc_to,
        authenticated_user_id,
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT account_id, user_id, balance, currency
                FROM accounts
                WHERE account_id IN (%s, %s)
                ORDER BY account_id
                FOR UPDATE
                """,
                (transfer_acc_from, transfer_acc_to),
            )

            accounts = cur.fetchall()

            if len(accounts) != 2:
                raise AccountNotFound("One or both accounts do not exist.")

            if accounts[0][3] != accounts[1][3]:
                raise InvalidTransfere("Cannot transfer between different currencies.")

            cur.execute(
                """
                UPDATE accounts
                SET balance = balance - %s
                WHERE account_id = %s
                    AND balance >= %s
                    AND user_id = %s
                """,
                (
                    transfer_amount,
                    transfer_acc_from,
                    transfer_amount,
                    authenticated_user_id,
                ),
            )
            if cur.rowcount != 1:
                raise InsufficientFunds("Insufficient funds.")

            cur.execute(
                """
                UPDATE accounts
                SET balance = balance + %s
                WHERE account_id = %s
                """,
                (transfer_amount, transfer_acc_to),
            )

            cur.execute(
                """
                INSERT INTO transactions (from_account, to_account, transaction_type, amount)
                VALUES (%s, %s, 'transfer', %s)
                """,
                (transfer_acc_from, transfer_acc_to, transfer_amount),
            )

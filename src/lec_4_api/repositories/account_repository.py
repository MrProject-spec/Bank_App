from psycopg.rows import dict_row
import psycopg



class AccountNotFound(Exception):
    pass

class WithdrawFail(Exception):
    pass



class AccountRepository():
    def get_balance_for_user(self, conn, account_id, owner_user_id):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                '''
                SELECT balance
                FROM accounts
                WHERE account_id = %s
                    AND user_id = %s 
                ''',
                (account_id, owner_user_id)
            )
            return cur.fetchone()

    def create_account(self, conn, account):
        with conn.cursor() as cur:
            cur.execute(
                '''
                INSERT INTO accounts (user_id, account_name, currency)
                VALUES (%s, %s, %s)
                ''',
                (account.user_id, account.account_name, account.currency)
            )

    def deposit_balance(self, conn, deposit):
            with conn.cursor() as cur:
                cur.execute(
                    '''
                    UPDATE accounts
                    SET balance = balance + %s
                    WHERE account_id =  %s
                        AND user_id = %s
                    ''',
                    (deposit.amount_to_deposit, deposit.account_id, deposit.user_id)
                )
                if cur.rowcount == 0:
                     raise AccountNotFound('Account not found.')


    def withdraw_balance(self, conn, withdraw):
            with conn.cursor() as cur:
                cur.execute(
                    '''
                    UPDATE accounts
                    SET balance = balance - %s
                    WHERE account_id =  %s
                        AND user_id = %s
                        AND balance >= %s
                    ''',
                    (withdraw.amount_to_withdraw, withdraw.account_id, withdraw.user_id, withdraw.amount_to_withdraw)
                )
                if cur.rowcount == 0:
                     raise WithdrawFail('Withdraw Fail to execute.')

    def transfer_from_to(self, conn, transfer):
         with conn.cursor() as cur: 
            cur.execute(
                '''
                SELECT account_id, user_id, balance
                FROM accounts
                WHERE account_id IN (%s, %s)
                ORDER BY account_id
                FOR UPDATE
                ''',
                (transfer.acc_from, transfer.acc_to)
            )

            accounts = cur.fetchall()

            if len(accounts) != 2:
                raise ValueError("One or both accounts do not exist.")

            cur.execute(
                '''
                UPDATE accounts
                SET balance = balance - %s
                WHERE account_id = %s
                    AND balance >= %s
                ''',
                (transfer.transfer_amount, transfer.acc_from, transfer.transfer_amount)
            )
            if cur.rowcount != 1:
                raise ValueError("Insufficient funds.")

            cur.execute(
                '''
                UPDATE accounts
                SET balance = balance + %s
                WHERE account_id = %s
                ''',
                (transfer.transfer_amount, transfer.acc_to)
            )


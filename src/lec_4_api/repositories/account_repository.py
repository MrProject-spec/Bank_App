from psycopg.rows import dict_row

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

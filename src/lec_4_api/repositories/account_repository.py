
class AccountRepository():
    def get_balance_for_user(self, conn, account_id, owner_user_id):
        with conn.cursor() as cur:
            cur.execute(
                '''
                SELECT balance
                FROM accounts
                WHERE id = %s
                    AND user_id = %s 
                ''',
                (account_id, owner_user_id)
            )
            return cur.fetchone()

    







class AccountRepository():
    
    def get_balance(self, conn, account_id):
        with conn.cursor() as cur:
            cur.execute(
                ...
            )
            return cur.fetchone()

        
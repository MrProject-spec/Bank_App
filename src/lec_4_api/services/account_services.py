from psycopg.errors import UniqueViolation, CheckViolation

class AccountServices():
    def __init__(self, account_repo):
        self.account_repo = account_repo

    def get_balance(self, conn , user_id, account_id):
        row = self.account_repo.get_balance_for_user(conn, account_id, user_id)

        if row is None:
            raise ValueError("Account not found.")

        return row['balance']

    def create_account(self, conn , account):
            self.account_repo.create_account(conn, account)
        
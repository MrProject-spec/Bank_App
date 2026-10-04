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

    def deposit_balance(self, conn, deposit):
        if deposit.amount_to_deposit <= 0:
            raise ValueError('Deposit amount must be greater than zero')
        self.account_repo.deposit_balance(conn, deposit)

    def withdraw_balance(self, conn, withdraw):
        if withdraw.amount_to_withdraw <= 0:
            raise ValueError('Withdraw amount must be greater than zero')
        self.account_repo.withdraw_balance(conn, withdraw)

    def transfer_from_to(self, conn, transfer):
        if transfer.acc_from == transfer.acc_to:
            raise ValueError('Cannot transfer to the same account.')
        if transfer.transfer_amount <= 0:
            raise ValueError('Transfer amount must be greater than zero.')
        self.account_repo.transfer_from_to(conn, transfer)
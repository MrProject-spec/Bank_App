from bank_api.core.error_handler import (
    AccountNotFound,
    InvalidAmount,
    InvalidTransfere,
)


class AccountServices:
    def __init__(self, account_repo):
        self.account_repo = account_repo

    def get_balance(self, session, account_id, authenticated_user_id):
        row = self.account_repo.get_balance_for_user(
            session, account_id, authenticated_user_id
        )
        if row is None:
            raise AccountNotFound("Account not found.")
        return row["balance"]

    def get_accounts(self, session, authenticated_user_id):
        return self.account_repo.get_accounts(session, authenticated_user_id)

    def create_account(
        self, session, account_account_name, account_currency, authenticated_user_id
    ):
        self.account_repo.create_account(
            session, account_account_name, account_currency, authenticated_user_id
        )


    def deposit_balance(
        self, session, account_id, amount_to_deposit, authenticated_user_id
    ):
        if amount_to_deposit <= 0:
            raise InvalidAmount("Deposit amount must be greater than zero")
        self.account_repo.deposit_balance(
            session, account_id, amount_to_deposit, authenticated_user_id
        )

    def withdraw_balance(
        self, session, account_id, amount_to_withdraw, authenticated_user_id
    ):
        if amount_to_withdraw <= 0:
            raise InvalidAmount("Withdraw amount must be greater than zero.")
        self.account_repo.withdraw_balance(
            session, account_id, amount_to_withdraw, authenticated_user_id
        )

    def transfer_from_to(
        self,
        session,
        transfer_amount,
        transfer_acc_from,
        transfer_acc_to,
        authenticated_user_id,
    ):
        if transfer_acc_from == transfer_acc_to:
            raise InvalidTransfere("Cannot transfer to the same account.")
        if transfer_amount <= 0:
            raise InvalidAmount("Transfer amount must be greater than zero.")
        self.account_repo.transfer_from_to(
            session,
            transfer_amount,
            transfer_acc_from,
            transfer_acc_to,
            authenticated_user_id,
        )

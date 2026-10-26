class BankError(Exception):
    status_code = 400

class AccountNotFound(BankError):
    status_code = 404

class InsufficientFunds(BankError):
    status_code = 400

class EmailAlreadyRegistered(BankError):
    status_code = 409

class InvalidCredentials(BankError):
    status_code = 401

class UserNotFound(BankError):
    status_code = 404

class InvalidAmount(BankError):
    status_code = 400

class InvalidTransfere(BankError):
    status_code = 400
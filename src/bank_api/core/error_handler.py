class BankError(Exception):
    status_code = 400

    # This here causes errors to return strings but also dict
    def __init__(
        self, detail: str | dict[str, str | dict[str, str]] = "Request failed."
    ):
        super().__init__(detail)
        self.detail = detail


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


class TableNotFound(BankError):
    status_code = 404


class DatabaseNotRunning(BankError):
    status_code = 503


class ServiceUnavailable(BankError):
    status_code = 503


class AuthRequired(BankError):
    status_code = 401


class AdminRequired(BankError):
    status_code = 403


class ExpiredSignature(BankError):
    status_code = 401


class InvalidToken(BankError):
    status_code = 401


class WrongRequest(BankError):
    status_code = 404

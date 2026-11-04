from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from psycopg.errors import CheckViolation, UniqueViolation
from sqlalchemy.exc import IntegrityError

from bank_api.core.error_handler import (
    EmailAlreadyRegistered,
    InvalidCredentials,
    UserNotFound,
)

ph = PasswordHasher()


class UserServices:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    def get_info(self, session, authenticated_user_id):
        row = self.user_repo.get_user_info(session, authenticated_user_id)

        if row is None:
            raise UserNotFound("User not found.")

        return row

    def create_user(self, session, user_name, user_email, user_password):
        hashed_password = ph.hash(user_password)
        try:
            self.user_repo.create_user(session, user_name, user_email, hashed_password)
        except IntegrityError as e:
            if isinstance(
                e.orig, UniqueViolation
            ):  # inegrity error is wrapper for psycorp driver errors, so here we unwrap it
                raise EmailAlreadyRegistered("Email already registered.") from e
            if isinstance(e.orig, CheckViolation):
                raise InvalidCredentials(
                    "Password does not meet the requirements."
                ) from e
            raise  # so no exception is swallawed here

    def login_auth(self, session, login_email, login_password):
        temp_user_info = self.user_repo.get_login(session, login_email)

        if temp_user_info is None:
            raise InvalidCredentials("Invalid email or password.")
        try:
            ph.verify(temp_user_info["password"], login_password)
        except VerifyMismatchError:
            raise InvalidCredentials("Invalid email or password.")

        if ph.check_needs_rehash(temp_user_info["password"]):
            new_hashed_password = ph.hash(login_password)
            self.user_repo.update_login(
                session, temp_user_info["user_id"], new_hashed_password
            )

        return temp_user_info

    def get_role(self, conn, authenticated_user_id) -> str:
        row = self.user_repo.get_role(conn, authenticated_user_id)
        if row is None:
            raise UserNotFound("User not found.")
        return row["role"]

    def soft_delete_user(self, user_id_to_deactivate, session):
        deactivated = self.user_repo.soft_delete_user(user_id_to_deactivate, session)
        if not deactivated:
            raise UserNotFound("User to deactivate not found.")

    def is_active(self, conn, user_id) -> bool:
        return self.user_repo.is_active(conn, user_id)

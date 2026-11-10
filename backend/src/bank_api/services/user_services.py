import logging

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from psycopg.errors import CheckViolation, UniqueViolation
from sqlalchemy import RowMapping
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bank_api.core.error_handler import (
    EmailAlreadyRegistered,
    InvalidCredentials,
    UserNotFound,
)
from bank_api.repositories.users_repository import UserRepository

logger = logging.getLogger(__name__)

ph = PasswordHasher()


class UserServices:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def get_info(self, session: Session, authenticated_user_id: int) -> RowMapping:
        row = self.user_repo.get_user_info(session, authenticated_user_id)

        if row is None:
            # This warning shouldnt happend as auth is checking already if user is valid
            logger.warning("User not found for user_id=%s", authenticated_user_id)
            raise UserNotFound("User not found.")

        return row

    def create_user(
        self, session: Session, user_name: str, user_email: str, user_password: str
    ) -> None:
        hashed_password = ph.hash(user_password)
        try:
            self.user_repo.create_user(session, user_name, user_email, hashed_password)
            session.commit()
        except IntegrityError as e:
            if isinstance(e.orig, UniqueViolation):
                # inegrity error is wrapper for psycorp driver errors, so here we unwrap it
                logger.info("registration rejected: email already registered")
                raise EmailAlreadyRegistered("Email already registered.") from e
            if isinstance(e.orig, CheckViolation):
                logger.info(
                    "Failed to register due to invalid requirements for password"
                )
                raise InvalidCredentials(
                    "Password does not meet the requirements."
                ) from e
            raise  # so no exception is swallawed here

    def login_auth(
        self, session: Session, login_email: str, login_password: str
    ) -> RowMapping:
        temp_user_info = self.user_repo.get_login(session, login_email)

        if temp_user_info is None:
            logger.warning("login failed: unknown email")
            raise InvalidCredentials("Invalid email or password.")
        try:
            ph.verify(temp_user_info["password"], login_password)
        except VerifyMismatchError:
            logger.warning(
                "login failed: wrong password user_id=%s", temp_user_info["user_id"]
            )
            raise InvalidCredentials("Invalid email or password.")

        if ph.check_needs_rehash(temp_user_info["password"]):
            new_hashed_password = ph.hash(login_password)
            self.user_repo.update_login(
                session, temp_user_info["user_id"], new_hashed_password
            )
            session.commit()

        return temp_user_info

    def get_role(self, session: Session, authenticated_user_id: int) -> str:
        row = self.user_repo.get_role(session, authenticated_user_id)
        if row is None:
            logger.warning(
                "Getting role failed due to User not found for user_id=%s",
                authenticated_user_id,
            )
            raise UserNotFound("User not found.")
        return row["role"]

    def soft_delete_user(self, session: Session, user_id_to_deactivate: int):
        deactivated = self.user_repo.soft_delete_user(session, user_id_to_deactivate)
        if not deactivated:
            logger.warning(
                "Deactivation user not found for user_id=%s", user_id_to_deactivate
            )
            raise UserNotFound("User to deactivate not found.")
        session.commit()

    def is_active(self, session: Session, user_id: int) -> bool:
        return self.user_repo.is_active(session, user_id)

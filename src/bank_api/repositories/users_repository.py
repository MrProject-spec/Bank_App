from sqlalchemy import RowMapping, func, select, update
from sqlalchemy.orm import Session

from bank_api.db.models.users import UsersDb


class UserRepository:
    def get_user_info(
        self, session: Session, authenticated_user_id: int
    ) -> RowMapping | None:
        stmt = select(UsersDb.user_id, UsersDb.name, UsersDb.email, UsersDb.role).where(
            UsersDb.user_id == authenticated_user_id, UsersDb.deleted_at.is_(None)
        )
        return session.execute(stmt).mappings().one_or_none()

    def create_user(
        self, session: Session, user_name: str, user_email: str, hashed_password: str
    ) -> None:
        user = UsersDb(name=user_name, password=hashed_password, email=user_email)
        session.add(user)
        session.flush()

    def get_login(self, session: Session, email: str) -> RowMapping | None:
        stmt = select(UsersDb.user_id, UsersDb.password).where(
            UsersDb.email == email, UsersDb.deleted_at.is_(None)
        )
        return session.execute(stmt).mappings().one_or_none()

    def update_login(
        self, session: Session, user_id: int, hashed_password: str
    ) -> None:
        stmt = (
            update(UsersDb)
            .where(UsersDb.user_id == user_id)
            .values(password=hashed_password)
        )
        session.execute(stmt)

    def get_role(
        self, session: Session, authenticated_user_id: int
    ) -> RowMapping | None:
        stmt = select(UsersDb.role).where(
            UsersDb.user_id == authenticated_user_id, UsersDb.deleted_at.is_(None)
        )
        return session.execute(stmt).mappings().one_or_none()

    def soft_delete_user(self, session: Session, user_id_to_delete: int) -> bool:
        stmt = (
            update(UsersDb)
            .where(UsersDb.user_id == user_id_to_delete, UsersDb.deleted_at.is_(None))
            .values(deleted_at=func.now())
            .returning(UsersDb.user_id)
        )
        return session.execute(stmt).scalar_one_or_none() is not None

    def is_active(self, session: Session, user_id: int) -> bool:
        stmt = select(UsersDb.user_id).where(
            UsersDb.user_id == user_id, UsersDb.deleted_at.is_(None)
        )
        return session.execute(stmt).first() is not None

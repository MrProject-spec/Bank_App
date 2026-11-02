from psycopg.rows import dict_row
from sqlalchemy import func, update

from bank_api.db.models.users import UsersDb


class UserRepository:
    def get_user_info(self, conn, authenticated_user_id) -> dict:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT user_id, name, email, role
                FROM users
                WHERE  user_id = %s
                    AND deleted_at IS NULL
                """,
                (authenticated_user_id,),
            )
            return cur.fetchone()

    def create_user(self, conn, hashed_password, user_name, user_email) -> None:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
                """,
                (user_name, user_email, hashed_password),
            )

    def get_login(self, conn, email) -> dict | None:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT user_id, password 
                FROM users
                WHERE email = %s
                    AND deleted_at IS NULL
                """,
                (email,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        return row

    def update_login(self, conn, user_id, hashed_password) -> None:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE users
                SET password = %s
                WHERE user_id = %s 
                """,
                (hashed_password, user_id),
            )

    def get_role(self, conn, authenticated_user_id) -> dict:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT role
                FROM users
                WHERE user_id = %s
                    AND deleted_at IS NULL
                """,
                (authenticated_user_id,),
            )
            return cur.fetchone()

    def soft_delete_user(self, user_id_to_delete, session) -> bool:
        stmt = (
            update(UsersDb)
            .where(UsersDb.user_id == user_id_to_delete, UsersDb.deleted_at.is_(None))
            .values(deleted_at=func.now())
            .returning(UsersDb.user_id)
        )
        return session.execute(stmt).scalar_one_or_none() is not None
    

    def is_active(self, conn, user_id) -> bool:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT deleted_at
                FROM users
                WHERE user_id = %s
                    and deleted_at is NULL
                """,
                (user_id,),
            )
            return cur.fetchone() is not None


from psycopg.rows import dict_row


class UserRepository():
    def get_user_info(self, conn, user_id):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                '''
                SELECT *
                FROM users
                WHERE  user_id = %s 
                ''',
                (user_id,)
            )
            return cur.fetchone()

    def create_user(self, conn, hashed_password, user):
        with conn.cursor() as cur:
            cur.execute(
                '''
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
                ''',
                (user.name, user.email, hashed_password)
            )

    def get_login(self, conn, email):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                '''
                SELECT password 
                FROM users
                WHERE email = %s
                ''',
                (email,)
            )        
            row = cur.fetchone()
        if row is None:
            return None
        return row['password']
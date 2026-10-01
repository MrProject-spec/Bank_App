
from psycopg.rows import dict_row


class UserRepository():
    def get_user_info(self, conn, user_id):
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                '''
                SELECT *
                FROM users
                WHERE id = %s 
                ''',
                (user_id,)
            )
            return cur.fetchone()

        


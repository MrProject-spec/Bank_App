from psycopg.errors import UniqueViolation, CheckViolation

class UserServices():
    def __init__(self, user_repo):
        self.user_repo = user_repo

    def get_info(self, conn , user_id):
        row = self.user_repo.get_user_info(conn, user_id)

        if row is None:
            raise ValueError("User not found.")

        return row

    def create_user(self, conn , user):
        try:
            self.user_repo.create_user(conn, user)
        except UniqueViolation:
            raise ValueError("Email already exist.")
        
        except CheckViolation:
            raise ValueError("Password does not meet the requirements.")
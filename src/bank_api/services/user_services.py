from psycopg.errors import UniqueViolation, CheckViolation
from argon2 import PasswordHasher

ph = PasswordHasher()

class UserServices():
    def __init__(self, user_repo):
        self.user_repo = user_repo

    def get_info(self, conn , authenticated_user_id):
        row = self.user_repo.get_user_info(conn, authenticated_user_id)

        if row is None:
            raise ValueError("User not found.")

        return row

    def create_user(self, conn , user_name, user_email, user_password):

        hashed_password = ph.hash(user_password) 
        
        try:
            self.user_repo.create_user(conn, hashed_password, user_name, user_email)
        except UniqueViolation:
            raise ValueError("Email already registered.")
        
        except CheckViolation:
            raise ValueError("Password does not meet the requirements.")

    def login_auth(self, conn, login_email, login_password):
        temp_user_info = self.user_repo.get_login(conn, login_email)

        if temp_user_info is None:
            raise ValueError("Invalid email or password.")
        try:
            ph.verify(temp_user_info["password"], login_password)
        except:
            raise ValueError("Invalid email or password.")

        if ph.check_needs_rehash(temp_user_info["password"]):
            new_hashed_password = ph.hash(login_password)
            self.user_repo.update_login(conn,  temp_user_info["user_id"], new_hashed_password)
    
        return temp_user_info

    def get_role(self, conn, authenticated_user_id) -> str:
        row = self.user_repo.get_role(conn, authenticated_user_id)
        if row is None:
            raise ValueError("User not found.")
        return row["role"]

    def deactivate_user(self, user_id_to_deactivate, conn):
        deactivated = self.user_repo.deactivate_user(user_id_to_deactivate, conn)
        if not deactivated:
            raise ValueError("User to deactivate not found.")
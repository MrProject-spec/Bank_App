from psycopg.errors import UniqueViolation, CheckViolation
from argon2 import PasswordHasher

ph = PasswordHasher()

class UserServices():
    def __init__(self, user_repo):
        self.user_repo = user_repo

    def get_info(self, conn , user_id):
        row = self.user_repo.get_user_info(conn, user_id)

        if row is None:
            raise ValueError('User not found.')

        return row

    def create_user(self, conn , user):

        hashed_password = ph.hash(user.password) 
        
        try:
            self.user_repo.create_user(conn, hashed_password, user)
        except UniqueViolation:
            raise ValueError('Email already registered.')
        
        except CheckViolation:
            raise ValueError('Password does not meet the requirements.')

    def login_auth(self, conn, login):
        login_stored = self.user_repo.get_login(conn, login.email)

        if login_stored is None:
            raise ValueError('Invalid email or password.')
        try:
            ph.verify(login_stored, login.password)
        except:
            raise ValueError('Invalid email or password.')

        return True
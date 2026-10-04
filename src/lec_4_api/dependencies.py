from .db.database import create_pool
from .config import load_config


from .repositories.users_repository import UserRepository
from .repositories.account_repository import AccountRepository

from .services.user_services import UserServices
from .services.account_services import AccountServices




config = load_config()
pool = create_pool(config)
def get_pool():
    return pool

user_repo = UserRepository()
user_service = UserServices(user_repo)
def get_user_service():
    return user_service


account_repo = AccountRepository()
account_service = AccountServices(account_repo)
def get_account_service():
    return account_service


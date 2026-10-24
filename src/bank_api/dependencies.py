from .db.database import create_pool
from .config import load_config, load_redis_config

from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from psycopg_pool import ConnectionPool 

from .repositories.users_repository import UserRepository
from .repositories.account_repository import AccountRepository

from .services.user_services import UserServices
from .services.account_services import AccountServices


config = load_config()
pool = create_pool(config)
def get_pool() -> ConnectionPool:
    return pool

user_repo = UserRepository()
user_service = UserServices(user_repo)
def get_user_service():
    return user_service


account_repo = AccountRepository()
account_service = AccountServices(account_repo)
def get_account_service():
    return account_service

redis_config = load_redis_config()
redis_client = Redis(
    host = redis_config["redis_host"],
    port = redis_config["redis_port"],
    db = 0,
    socket_connect_timeout = 2,
    socket_timeout = 2,
    retry=Retry(NoBackoff(), 0),
    )

def get_redis() -> Redis:
    return redis_client
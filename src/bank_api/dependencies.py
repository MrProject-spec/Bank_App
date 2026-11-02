from fastapi import Request
from psycopg_pool import ConnectionPool
from redis import Redis

from .repositories.account_repository import AccountRepository
from .repositories.users_repository import UserRepository
from .services.account_services import AccountServices
from .services.user_services import UserServices


def get_pool(request: Request) -> ConnectionPool:
    return request.app.state.pool

def get_sqlengine(request: Request):
    return request.app.state.engine


def get_session(request: Request):
    session = request.app.state.session_factory()
    try:
        yield session 
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close() 


user_repo = UserRepository()
user_service = UserServices(user_repo)


def get_user_service():
    return user_service


account_repo = AccountRepository()
account_service = AccountServices(account_repo)


def get_account_service():
    return account_service


def get_redis(request: Request) -> Redis:
    return request.app.state.redis_client

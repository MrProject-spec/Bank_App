import logging

import psycopg
from fastapi import APIRouter, Depends, Request
from psycopg_pool import PoolTimeout
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from bank_api.api.limiter import local_limiter
from bank_api.core.error_handler import (
    DatabaseNotRunning,
    InvalidCredentials,
    ServiceUnavailable,
    TableNotFound,
)
from bank_api.core.security import get_token_user_id, require_admin
from bank_api.db.models.accounts import AccountsDB
from bank_api.db.models.transactions import TransactionDB
from bank_api.db.models.users import UsersDb
from bank_api.dependencies import (
    get_redis,
    get_session,
    get_sqlengine,
    get_user_service,
)

logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_TABLES = {
    "users": UsersDb,
    "accounts": AccountsDB,
    "transactions": TransactionDB,
}
HIDDEN_COL = {"password"}


@router.get("/api/table_info", dependencies=[Depends(require_admin)])
def get_tables(info: str = "users", session: Session = Depends(get_session)):
    model = ALLOWED_TABLES.get(info)
    if model is None:
        logger.info("Table for %s was not found", info)
        raise TableNotFound("Table not found.")
    cols = [
        c for c in model.__table__.c if c.name not in HIDDEN_COL
    ]  # it will select all columns but not password column
    return session.execute(select(*cols).limit(100)).mappings().all()


# No session needed here as its for ORM work
@router.get("/api/db/health", dependencies=[Depends(require_admin)])
def status_db(sqlengine=Depends(get_sqlengine)):
    try:
        with sqlengine.connect() as conn:
            conn.scalar(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except (
        SQLAlchemyError,
        psycopg.Error,
        PoolTimeout,
    ):  # This psy eeror can be romoved after full migration
        logger.exception("Database health check failed")
        raise DatabaseNotRunning({"status": "error", "database": "unavailable"})


@router.get("/health")
@local_limiter.limit("20/minute")
def health_check(
    request: Request,
    redis_client: Redis = Depends(get_redis),
    sqlpool=Depends(get_sqlengine),
):
    checks = {}

    # PSQL check
    try:
        with sqlpool.connect() as conn:
            conn.scalar(
                text("SELECT 1")
            )  # scalar instead of execute b c only one value is needed
        checks["database"] = "ok"
    except (SQLAlchemyError, psycopg.Error, PoolTimeout):
        checks["database"] = "error"

    # REDIS check
    try:
        redis_client.ping()  # This will always fail on local test if redis not installed
        checks["redis"] = "ok"
    except RedisError:
        checks["redis"] = "error"

    # Determine overall status
    if all(status == "ok" for status in checks.values()):
        return {"status": "ok", "checks": checks}
    else:
        logger.exception("Health check failed, database or redis is down")
        raise ServiceUnavailable({"status": "unavailable", "checks": checks})


@router.delete(
    "/api/user/deactivate", status_code=204, dependencies=[Depends(require_admin)]
)
def soft_delete_user(
    user_id_to_deactivate: int,
    admin_id: int = Depends(get_token_user_id),
    session=Depends(get_session),
    user_service=Depends(get_user_service),
):
    if user_id_to_deactivate == admin_id:
        logger.exception(
            "Admin attempt to deactivate yourself for user_id=%s", user_id_to_deactivate
        )
        raise InvalidCredentials("You cannot deactivate yourself.")
    user_service.soft_delete_user(session, user_id_to_deactivate)

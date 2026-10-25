import psycopg
from fastapi import APIRouter, HTTPException, Depends, Request
from redis import Redis
from redis.exceptions import RedisError

from bank_api.dependencies import get_pool, get_user_service
from bank_api.core.security import require_admin, get_token_user_id
from ..dependencies import get_redis

from bank_api.api.limiter import limiter

router = APIRouter()

ALLOWED_TABLES = {"users", "accounts"}
@router.get("/api/table_info", dependencies=[Depends(require_admin)])
def get_tables(info = "users", pool = Depends(get_pool)):
    if info not in ALLOWED_TABLES:
        raise HTTPException(
            status_code=404,
            detail="Table not found."
        )
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT *
                FROM {info}
                """
            )
            return cur.fetchall()

@router.delete("/api/user/deactivate",status_code=204, dependencies=[Depends(require_admin)])
def deactivate_user(
    user_id_to_deactivate : int,
    admin_id: int = Depends(get_token_user_id),
    pool = Depends(get_pool),    
    user_service = Depends(get_user_service)
    ):
    if user_id_to_deactivate == admin_id:
        raise HTTPException(status_code=400, detail="You cannot deactivate yourself.")
    try:
        with pool.connection() as conn:
            user_service.deactivate_user(user_id_to_deactivate, conn)            
    except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))


@router.get("/db/health", dependencies=[Depends(require_admin)])
def status_db(pool = Depends(get_pool)):
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")
        return {"status" : "ok", "database" : "connected"}
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "database": "unavailable",
            },
        )

@router.get("/health")
@limiter.limit("5/minute")
def health_check(request: Request, pool = Depends(get_pool), redis_client: Redis = Depends(get_redis)):
    checks = {}

    # PSQL check
    try:
        with pool.connection(timeout=2) as conn:
            conn.execute("SELECT 1")
        checks["database"] = "ok" 
    except psycopg.Error:
        checks["database"] = "error"

    # REDIS check
    try:
        redis_client.ping()
        checks["redis"] = "ok"
    except RedisError:
        checks["redis"] = "error"


    # Determine overall status
    if all(status == "ok" for status in checks.values()):
        return {"status": "ok", "checks": checks}
    else:
        raise HTTPException(status_code=503,detail={"status": "unavailable","checks": checks})

    
    
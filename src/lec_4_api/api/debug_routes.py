from fastapi import APIRouter, HTTPException, Depends
from ..dependencies import get_pool

router = APIRouter()

ALLOWED_TABLES = {"users", "accounts"}
@router.get('/api/table_info')
def get_tables(info = 'users', pool = Depends(get_pool)):
    if info not in ALLOWED_TABLES:
        raise HTTPException(
            status_code=404,
            detail='Table not found.'
        )
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f'''
                SELECT *
                FROM {info}
                '''
            )
            return cur.fetchall()


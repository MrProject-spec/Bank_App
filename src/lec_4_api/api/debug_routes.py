from fastapi import APIRouter, HTTPException, Depends, Body

from lec_4_api.dependencies import get_pool, get_user_service
from lec_4_api.core.security import require_admin, get_token_user_id

router = APIRouter()

ALLOWED_TABLES = {"users", "accounts"}
@router.get('/api/table_info', dependencies=[Depends(require_admin)])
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

@router.delete('/api/user/deactivate',status_code=204, dependencies=[Depends(require_admin)])
def deactivate_user(
    user_id_to_deactivate : int,
    admin_id: int = Depends(get_token_user_id),
    pool = Depends(get_pool),    
    user_service = Depends(get_user_service)
    ):
    if user_id_to_deactivate == admin_id:
        raise HTTPException(status_code=400, detail='You cannot deactivate yourself.')
    try:
        with pool.connection() as conn:
            user_service.deactivate_user(user_id_to_deactivate, conn)            
    except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

    
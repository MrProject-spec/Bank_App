from fastapi import APIRouter, HTTPException, Depends, Body
from ..dependencies import get_pool, get_user_service

from ..core.security import require_admin, get_token_user_id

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

@router.delete('/api/user/delete',status_code=204, dependencies=[Depends(require_admin)])
def delete_user(
    user_id_to_delete : int,
    admin_id: int = Depends(get_token_user_id),
    pool = Depends(get_pool),    
    user_service = Depends(get_user_service)
    ):
    if user_id_to_delete == admin_id:
        raise HTTPException(status_code=400, detail='You cannot delete yourself.')
    try:
        with pool.connection() as conn:
            user_service.delete_user(user_id_to_delete, conn)            
    except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

    
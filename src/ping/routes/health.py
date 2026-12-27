from fastapi import APIRouter

from ping.db import get_connection

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/db")
def check_db():
    with get_connection() as connection:
        row = connection.execute("SELECT 1").fetchone()
    return {"db": row[0]}
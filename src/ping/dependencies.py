from fastapi import Cookie, HTTPException, status
from ping.db import get_connection
from ping.security import hash_token


def current_user(session: str | None = Cookie(default=None)):
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User unauthorized"
        )

    with get_connection() as connection:
        row = connection.execute(
            '''SELECT users.id, users.email FROM sessions
               JOIN users ON users.id = sessions.user_id
               WHERE sessions.token_hash = %s AND sessions.expires_at > now()''',
               (hash_token(session),)
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User unauthorized"
            
        )
    return {"id": row[0], "email": row[1]}
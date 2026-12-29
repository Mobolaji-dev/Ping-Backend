import psycopg
from fastapi import APIRouter, HTTPException, status, Response, Depends, Cookie
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from datetime import datetime, timezone, timedelta

from ping.db import get_connection
from ping.security import hash_password, verify_password, create_token, hash_token
from ping.dependencies import current_user

router = APIRouter(prefix="/auth", tags=["auth"])

class CreateUserRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lower_case(cls, value: str) -> str:
        return value.lower()
    
class LoginUserRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    email: EmailStr
    password: str = Field(max_length=128)

    @field_validator("email")
    @classmethod
    def lower_case(cls, value: str) -> str:
        return value.lower()
    

# Sign up 
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def create_user(data: CreateUserRequest):
    password_hash = hash_password(data.password)

    try:
        with get_connection() as connection:
            row = connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
                (data.name, data.email, password_hash)
            ).fetchone()

    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    return {"id": row[0], "email": data.email}


# Login
@router.post("/login", status_code=status.HTTP_200_OK)
def login_user(payload: LoginUserRequest, response: Response):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, email, password_hash FROM users WHERE email = %s",
            (payload.email,)
        ).fetchone()

    if (row is None or not verify_password(row[2], payload.password)):
        raise HTTPException (
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    with get_connection() as connection:
        connection.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (%s, %s, %s)",
            (hash_token(token), row[0], expires_at)
        )

    response.set_cookie(
        key="session",
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=7*24*60*60
    )

    return {"id": row[0], "email": row[1]}

# current user
@router.get("/me",  status_code=status.HTTP_200_OK)
def user_current(user = Depends(current_user)):
    return user


# Logout
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def user_logout(response: Response, session: str | None = Cookie(default=None)):
    if session:
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM sessions WHERE token_hash = %s",
                (hash_token(session),)
           )
    response.delete_cookie("session")
    return None       


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def user_logout_all(response: Response, user = Depends(current_user) ):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM sessions WHERE user_id = %s",
            (user["id"],)
        )
    response.delete_cookie("session")
    return None
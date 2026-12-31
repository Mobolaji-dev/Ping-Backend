from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, ConfigDict
from psycopg.rows import dict_row
from uuid import UUID

from ping.dependencies import current_user
from ping.security import is_safe_url
from ping.db import get_connection



router = APIRouter(prefix="/projects", tags=["projects"])

class AddUrlRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )
    name: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=1, max_length=2000 )
    interval_seconds: int = Field(default=60, ge=30, le=3600)


MAX_PROJECTS_PER_USER = 10

@router.post("", status_code=status.HTTP_201_CREATED)
def add_url(data: AddUrlRequest, user=Depends(current_user)):
    if not is_safe_url(data.url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL is not allowed",
        )

    with get_connection() as connection:
        cursor = connection.cursor(row_factory=dict_row)

        count = cursor.execute(
            "SELECT COUNT(*) AS total FROM projects WHERE user_id = %s",
            (user["id"],),
        ).fetchone()

        if count["total"] >= MAX_PROJECTS_PER_USER:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Project limit reached",
            )

        project = cursor.execute(
            """
            INSERT INTO projects (user_id, name, url, interval_seconds)
            VALUES (%s, %s, %s, %s)
            RETURNING id, name, url, status, interval_seconds, is_active
            """,
            (user["id"], data.name, data.url, data.interval_seconds),
        ).fetchone()

    return project


@router.get("", status_code=status.HTTP_200_OK)
def list_projects(user=Depends(current_user)):
    with get_connection() as connection:
        cursor = connection.cursor(row_factory=dict_row)

        projects = cursor.execute(
            """
            SELECT id, name, url, status, interval_seconds, is_active
            FROM projects
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user["id"],),
        ).fetchall()

    return projects


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_url(project_id: UUID, user=Depends(current_user)):
    with get_connection() as connection:
        row = connection.execute(
            "DELETE FROM projects WHERE id = %s AND user_id = %s RETURNING id",
            (project_id, user["id"],)
        ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    return None
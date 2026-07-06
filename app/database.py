import os
from datetime import datetime
from typing import Any

import psycopg2
from psycopg2.extras import Json, RealDictCursor


DB_HOST = os.getenv("POSTGRES_HOST", "postgres")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_NAME = os.getenv("POSTGRES_DB", "posts_db")
DB_USER = os.getenv("POSTGRES_USER", "posts_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "posts_password")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def init_db() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY,
                    text TEXT NOT NULL,
                    created_date TIMESTAMP NOT NULL,
                    rubrics JSONB NOT NULL
                )
                """
            )
        conn.commit()


def row_to_dict(row: dict[str, Any]) -> dict[str, Any]:
    created_date = row["created_date"]
    if isinstance(created_date, datetime):
        created_date = created_date.isoformat(sep=" ")

    return {
        "id": row["id"],
        "text": row["text"],
        "created_date": created_date,
        "rubrics": row["rubrics"],
    }


def json_value(value: Any) -> Json:
    return Json(value)

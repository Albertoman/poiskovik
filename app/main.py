import time

from fastapi import FastAPI, HTTPException, Query

from app.database import get_connection, init_db, row_to_dict
from app.search import delete_from_index, get_es, search_ids

app = FastAPI(
    title="Document Search Service",
    version="1.0.0",
    description="Поиск по текстам документов из CSV. Данные хранятся в PostgreSQL, поиск выполняется через Elasticsearch.",
)


def wait_for_postgres(attempts: int = 30) -> None:
    last_error = None

    for _ in range(attempts):
        try:
            init_db()
            return
        except Exception as exc:
            last_error = exc
            time.sleep(1)

    raise RuntimeError(f"PostgreSQL is not available: {last_error}")


@app.on_event("startup")
def startup() -> None:
    wait_for_postgres()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/search")
def search(q: str = Query(..., min_length=1)) -> dict:
    es = get_es()
    ids = search_ids(es, q)

    if not ids:
        return {"total": 0, "items": []}

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, text, created_date, rubrics
                FROM posts
                WHERE id = ANY(%s)
                ORDER BY created_date DESC
                LIMIT 20
                """,
                (ids,),
            )
            rows = cur.fetchall()

    items = [row_to_dict(row) for row in rows]
    return {"total": len(items), "items": items}


@app.delete("/documents/{post_id}")
def delete_document(post_id: int) -> dict:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM posts WHERE id = %s", (post_id,))
            row = cur.fetchone()

            if row is None:
                raise HTTPException(status_code=404, detail="Document not found")

            cur.execute("DELETE FROM posts WHERE id = %s", (post_id,))
        conn.commit()

    es = get_es()
    delete_from_index(es, post_id)

    return {"status": "deleted", "id": post_id}

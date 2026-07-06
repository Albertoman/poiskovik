import csv
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.database import get_connection, init_db, json_value
from app.csv_utils import parse_rubrics
from app.search import INDEX_NAME, create_index, get_es, index_document


def wait_for_elasticsearch(es, attempts: int = 30) -> None:
    for _ in range(attempts):
        try:
            if es.ping():
                return
        except Exception:
            pass
        time.sleep(1)

    raise RuntimeError("Elasticsearch is not available")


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


def load_csv(csv_path: str) -> None:
    wait_for_postgres()

    es = get_es()
    wait_for_elasticsearch(es)

    if es.indices.exists(index=INDEX_NAME):
        es.indices.delete(index=INDEX_NAME)
    create_index(es)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM posts")

            with open(csv_path, encoding="utf-8", newline="") as file:
                reader = csv.DictReader(file)

                for row_number, row in enumerate(reader, start=1):
                    post_id = int(row["id"]) if row.get("id") else row_number
                    text = row["text"]
                    created_date = row["created_date"]
                    rubrics = parse_rubrics(row["rubrics"])

                    cur.execute(
                        """
                        INSERT INTO posts (id, text, created_date, rubrics)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (post_id, text, created_date, json_value(rubrics)),
                    )
                    index_document(es, post_id, text)

        conn.commit()

    es.indices.refresh(index=INDEX_NAME)
    print("Imported")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/load_csv.py data/posts.csv")
        raise SystemExit(1)

    load_csv(sys.argv[1])

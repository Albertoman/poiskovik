import os

from elasticsearch import Elasticsearch, NotFoundError

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://elasticsearch:9200")
INDEX_NAME = "posts"


def get_es() -> Elasticsearch:
    return Elasticsearch(ES_URL)


def create_index(es: Elasticsearch) -> None:
    if es.indices.exists(index=INDEX_NAME):
        return

    es.indices.create(
        index=INDEX_NAME,
        mappings={
            "properties": {
                "id": {"type": "integer"},
                "text": {"type": "text"},
            }
        },
    )


def index_document(es: Elasticsearch, post_id: int, text: str) -> None:
    es.index(
        index=INDEX_NAME,
        id=post_id,
        document={"id": post_id, "text": text},
    )


def search_ids(es: Elasticsearch, query: str, size: int = 1000) -> list[int]:
    if not es.indices.exists(index=INDEX_NAME):
        return []

    result = es.search(
        index=INDEX_NAME,
        query={"match": {"text": query}},
        size=size,
        _source=["id"],
    )

    return [int(hit["_source"]["id"]) for hit in result["hits"]["hits"]]


def delete_from_index(es: Elasticsearch, post_id: int) -> None:
    try:
        es.delete(index=INDEX_NAME, id=post_id)
    except NotFoundError:
        pass

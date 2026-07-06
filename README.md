# Document Search Service

Небольшой сервис для поиска по текстам документов из `posts.csv`.

Используемый стек:

- FastAPI — HTTP API;
- PostgreSQL — хранение документов;
- Elasticsearch — поиск по полю `text`;
- Docker Compose — запуск приложения и зависимостей.

ORM не использовал специально: для тестового задания достаточно нескольких SQL-запросов через `psycopg2`, так код проще читать и проверять.

## Данные

В описании задания указан столбец `id`, но в приложенном CSV его нет. В файле есть такие колонки:

```text
text,created_date,rubrics
```

Поэтому при загрузке используется простое правило:

```python
post_id = int(row["id"]) if row.get("id") else row_number
```

Если в CSV есть `id`, берём его. Если нет — используем номер строки, начиная с 1.

## Как устроено хранение

В PostgreSQL лежит полная запись:

```text
id
text
created_date
rubrics
```

В Elasticsearch индексируется только то, что нужно для поиска:

```text
id
text
```

Поиск работает в два шага:

1. Elasticsearch ищет подходящие документы по `text` и возвращает `id`.
2. Приложение берёт эти документы из PostgreSQL, сортирует по `created_date DESC` и отдаёт первые 20.

## Структура проекта

```text
simple_search_service/
├── app/
│   ├── main.py          # FastAPI endpoints
│   ├── database.py      # подключение к PostgreSQL
│   ├── search.py        # работа с Elasticsearch
│   └── csv_utils.py     # разбор поля rubrics
├── scripts/
│   ├── load_csv.py      # загрузка CSV в PostgreSQL и Elasticsearch
│   └── analyze_csv.py   # небольшой анализ CSV
├── tests/
│   └── test_parse_rubrics.py
├── data/              # сюда положить posts.csv локально
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── docs.json
```

## Запуск

```bash
docker compose up -d --build
```

Проверить контейнеры:

```bash
docker compose ps
```

## Загрузка данных

```bash
docker compose exec app python scripts/load_csv.py data/posts.csv
```

Скрипт очищает старые данные, создаёт таблицу `posts`, создаёт индекс `posts` в Elasticsearch и загружает документы из CSV.

## API

Проверка, что приложение запущено:

```bash
curl "http://localhost:8000/health"
```

Поиск:

```bash
curl "http://localhost:8000/search?q=конкурс"
```

Удаление документа:

```bash
curl -X DELETE "http://localhost:8000/documents/1"
```

Swagger UI:

```text
http://localhost:8000/docs
```

OpenAPI-схема также сохранена в файле `docs.json`.

## Анализ CSV

```bash
docker compose exec app python scripts/analyze_csv.py data/posts.csv
```

На приложенном файле получается:

```text
Columns: ['text', 'created_date', 'rubrics']
Rows: 1500
Has id column: False
Date min: 2019-01-02 18:44:51
Date max: 2019-12-31 18:00:08
Text length min: 80
Text length avg: 888.85
Text length max: 16123
```

## Тесты

```bash
docker compose exec app pytest -q
```

## Комментарии по решению

Сортировка выполняется в PostgreSQL, а не в Elasticsearch, потому что по условию индекс содержит только `id` и `text`. Для текущего датасета этого достаточно. Если бы документов было много, я бы добавил `created_date` в индекс и сортировал результат сразу в Elasticsearch.

Удаление сделано последовательно: сначала запись удаляется из PostgreSQL, потом из Elasticsearch. Если документа нет в индексе, ошибка игнорируется, потому что нужное состояние уже достигнуто — в индексе этого документа нет.


## Что не коммитится

Файл `data/posts.csv` не добавлен в репозиторий. Его нужно положить локально перед импортом:

```bash
mkdir -p data
cp /path/to/posts.csv data/posts.csv
```

Причина простая: данные приходят отдельным файлом из задания, а в репозитории достаточно оставить код, Docker-конфиг, тесты, README и `docs.json`.

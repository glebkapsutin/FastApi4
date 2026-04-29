# Контрольная работа №4 (FastAPI)

Репозиторий содержит реализацию заданий:
- 9.1 — Alembic миграции БД для `Product`;
- 10.1 — пользовательские исключения и обработчики ошибок;
- 10.2 — валидация входных данных и кастомный обработчик validation error;
- 11.1 — модульные тесты;
- 11.2 — асинхронные тесты (`pytest-asyncio`, `httpx.AsyncClient + ASGITransport`, `Faker`).

## Структура

- `app/` — код FastAPI-приложения
- `alembic/` — миграции БД
- `scripts/seed_products_stage1.py` — добавление двух записей после первой миграции
- `tests/` — sync/async тесты

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Миграции (задание 9.1)

### Шаг 1: применить первую миграцию (создать таблицу products без description)

```bash
alembic upgrade 0001_create_products_table
```

### Шаг 2: добавить две записи в таблицу

```bash
python scripts/seed_products_stage1.py
```

### Шаг 3: применить вторую миграцию (добавить description NOT NULL)

```bash
alembic upgrade head
```

### Проверка

```bash
python - <<'PY'
import sqlite3
con = sqlite3.connect('kr4.db')
cur = con.cursor()
cur.execute("PRAGMA table_info(products)")
print(cur.fetchall())
cur.execute("SELECT id, title, price, count, description FROM products")
print(cur.fetchall())
con.close()
PY
```

## Запуск приложения

```bash
uvicorn app.main:app --reload
```

Документация API:
- `http://127.0.0.1:8000/docs`

## Как проверить основную функциональность

### 10.1 — custom exceptions

```bash
curl -i http://127.0.0.1:8000/demo/custom-a
curl -i http://127.0.0.1:8000/demo/custom-b/777
```

Ожидается:
- ответы с корректным `status_code` и форматом ошибки (`error_code`, `message`).

### 10.2 — validation + custom validation error handler

```bash
curl -i -X POST http://127.0.0.1:8000/validate-user \
  -H "Content-Type: application/json" \
  -d '{"username":"alex","age":16,"email":"bad","password":"123"}'

curl -i -X POST http://127.0.0.1:8000/validate-user \
  -H "Content-Type: application/json" \
  -d '{"username":"alex","age":21,"email":"alex@example.com","password":"qwerty123"}'
```

Ожидается:
- для невалидных данных — `422` и кастомный JSON-формат ошибки;
- для валидных — `200` и echo-объект.

### Базовые endpoint'ы для тестов 11.2

```bash
curl -i -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"username":"bob","age":25}'

curl -i http://127.0.0.1:8000/users/1
curl -i -X DELETE http://127.0.0.1:8000/users/1
curl -i http://127.0.0.1:8000/users/1
```

## Команды тестирования ключевых сценариев

### Все тесты

```bash
pytest -v
```

### Только sync-тесты (11.1)

```bash
pytest -v tests/test_sync.py
```

### Только async-тесты (11.2)

```bash
pytest -v tests/test_async_users.py
```

## Что именно покрыто тестами

- custom exception A/B;
- custom validation handler;
- `/users` create/get/delete;
- 404 для несуществующего пользователя;
- повторное удаление пользователя (404);
- асинхронные тесты через `AsyncClient + ASGITransport`;
- генерация данных через `Faker`;
- изоляция состояния in-memory хранилища между тестами.

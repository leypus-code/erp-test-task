# Тестовое задание — Middle Backend (Python)

Репозиторий содержит:
1) Даталогическую схему БД (PostgreSQL) + дерево категорий
2) SQL-запросы по пункту 2 (2.1–2.3) + view "Топ-5 товаров за последний месяц"
3) Сервис REST API "Добавление товара в заказ" (FastAPI + SQLAlchemy) с проверкой остатков и upsert позиций

## Стек
- Python 3.12
- FastAPI, SQLAlchemy 2.x
- PostgreSQL 16
- Docker Compose

## Структура
- `sql/01_schema.sql` — схема БД (DDL)
- `sql/02_seed.sql` — тестовые данные
- `sql/03_queries.sql` — init-скрипт для Postgres (создание view + комментарии оптимизации)
- `sql/queries.sql.txt` — все запросы по пункту 2 (2.1–2.3.2) в одном файле
- `docs/schema.md` — описание модели данных и оптимизаций
- `app/main.py` — REST API сервис

## Запуск
Требования: установлен Docker Desktop.

```bash
docker compose up --build

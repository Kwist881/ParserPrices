## Price Tracker Parser

Система для отслеживания цен на товары из интернет-магазинов (Ozon, Wildberries, eBay — только публичные данные).

### Возможности

- **Парсер цен**: периодически обходит товары в БД и обновляет цены.
- **История цен**: хранит все изменения цен по каждому товару.
- **Уведомления**: подписка на товары и уведомления при снижении цены (через Telegram-бота).
- **REST API (FastAPI)**: управление товарами, историями цен и подписками.
- **Telegram-бот**: простой интерфейс для пользователей.
- **Docker-compose**: быстрый запуск всех компонентов.

### Структура проекта

- `backend/` — FastAPI + SQLAlchemy
  - `main.py` — точка входа API
  - `database.py` — подключение к БД
  - `models.py` — модели БД (`products`, `price_history`, `subscriptions`, `users`)
  - `schemas.py` — Pydantic-схемы
  - `routers/` — роутеры (`products`, `subscriptions`)
- `parser/`
  - `main.py` — планировщик и логика обхода товаров
  - `ozon.py`, `wb.py`, `ebay.py` — заглушки парсеров для магазинов
- `bot/`
  - `main.py` — Telegram-бот (aiogram)
- `docker-compose.yml` — запуск backend + parser + bot
- `requirements.txt` — зависимости Python

### Поддерживаемые магазины

- **Ozon** (`ozon.py`)
- **Wildberries** (`wb.py`)
- **eBay** (`ebay.py`)

Сейчас парсеры реализованы как заглушки — их можно доработать под реальные HTML-страницы (Playwright/BS4).

### Установка и запуск (локально)

1. **Установить зависимости**:

```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Запустить API**:

```bash
uvicorn backend.main:app --reload
```

API будет доступно по адресу: `http://127.0.0.1:8000`

Документация Swagger: `http://127.0.0.1:8000/docs`

3. **Запустить парсер** (в отдельном терминале):

```bash
python -m parser.main
```

4. **Запустить Telegram-бота**:

Создайте `.env` или задайте переменные окружения:

- `BOT_TOKEN` — токен бота от BotFather
- `BACKEND_URL` — URL до бэкенда (`http://localhost:8000`)

```bash
set BOT_TOKEN=your_token_here
set BACKEND_URL=http://localhost:8000
python -m bot.main
```

### Запуск через Docker Compose

```bash
docker-compose up
```

Будут подняты:

- `backend` — FastAPI API (порт 8000)
- `parser` — сервис-парсер
- `bot` — Telegram-бот (требуется переменная `BOT_TOKEN`)

Перед запуском укажите `BOT_TOKEN` в окружении:

```bash
set BOT_TOKEN=your_token_here
docker-compose up
```

### Основные эндпоинты API

- **Товары**
  - `POST /products/` — добавить товар
    - тело: `{ "title": "iPhone 14", "url": "https://..." }`
  - `GET /products/` — список товаров
  - `GET /products/{id}` — товар + история цен
  - `DELETE /products/{id}` — удалить товар
  - `GET /products/{id}/history` — история цен

- **Подписки**
  - `POST /subscriptions/?telegram_id=123456` — создать подписку
    - тело: `{ "product_id": 1, "target_price": 62000 }`
  - `GET /subscriptions/?telegram_id=123456` — список подписок пользователя
  - `DELETE /subscriptions/{id}?telegram_id=123456` — удалить подписку

### Telegram-бот

Команды:

- `/start` — помощь
- `/add <URL> <цена>` — добавить товар и подписку
- `/list` — посмотреть свои подписки
- `/unsubscribe <id>` — удалить подписку

### Тесты

Запуск тестов:

```bash
pytest
```

Рекомендуемые тесты:

- тесты API (`backend`):
  - создание/получение/удаление товара
  - создание/получение/удаление подписки
- тесты моделей БД:
  - сохранение истории цен
- тесты парсера:
  - обработка заглушечного HTML / заглушечных функций парсинга



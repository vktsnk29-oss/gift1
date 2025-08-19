# AutoGifts Stars Bot — Production

Функции:
- Покупка подарков Telegram за Stars (XTR) вручную
- Реферальная программа 5% с пополнений (на внутренний баланс)
- Вывод Stars подарком (/withdraw)
- Вебхуки через FastAPI + Uvicorn
- Health: `/healthz`, Метрики: `/metrics` (Prometheus)
- PostgreSQL + Alembic (миграции)
- Идемпотентность платежей (уникальный `telegram_payment_charge_id`)
- Готовый Docker/Docker Compose

## Запуск локально (Docker)

```bash
cp .env.example .env
# в .env задайте BOT_TOKEN и WEBHOOK_URL (например, через ngrok или домен)
docker compose up --build
```

Бот поднимет вебсервер на `${PORT}` и будет слушать путь `${URL_PATH}/{bot_id}`.
Проверьте `/healthz` и `/metrics`.

## Миграции
При старте контейнера выполняется `alembic upgrade head`. Для разработки:
```bash
alembic revision -m "change" --autogenerate
alembic upgrade head
```

## Продова рекомендации
- Поставьте reverse-proxy (Caddy/Nginx) с TLS
- Настройте алёрты по метрикам и логу ошибок
- Включите автоперезапуск контейнера и мониторинг

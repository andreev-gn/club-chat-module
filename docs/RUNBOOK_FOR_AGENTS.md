# RUNBOOK_FOR_AGENTS

## Локальный запуск
```bash
cd docker
TELEGRAM_BOT_TOKEN=*** TELEGRAM_CHAT_ID=-1001234567890 docker compose up --build
```

## Smoke checks
1. Health:
   - `GET http://localhost:8000/health`
2. Комнаты:
   - `GET http://localhost:8000/api/v1/rooms`
3. История:
   - `GET http://localhost:8000/api/v1/messages?room_slug=general`
4. Отправка из web:
   - `POST /api/v1/messages?telegram_user_id=<id>`
5. Проверка Telegram -> web:
   - отправить текст в Telegram-группу и убедиться, что сообщение появилось в UI.

## Диагностика
- Backend logs: `docker compose logs backend -f`
- Migration logs: `docker compose logs migrate -f`
- Проверка БД:
  ```bash
  docker compose exec postgres psql -U chat -d chat_db -c "select id, source, body from messages order by id desc limit 20;"
  ```

## Частые проблемы
- `telegram_bridge_enabled=false` в `/health`:
  - не задан `TELEGRAM_BOT_TOKEN` или `TELEGRAM_CHAT_ID`.
- Нет входящих из Telegram:
  - возможно, на боте включен webhook (для polling его нужно отключить).
- Дубли:
  - проверяется уникальностью `(telegram_chat_id, telegram_message_id)`.

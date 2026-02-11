# ARCHITECTURE: Club Chat Module

## Компоненты
1. **PHP Mini App (host)**
   - Получает `window.Telegram.WebApp.initData`.
   - Открывает standalone frontend чата.
2. **Frontend (Nginx static)**
   - UI чата.
   - REST + SSE коммуникация с backend.
3. **Backend (FastAPI)**
   - Auth verification Telegram initData.
   - CRUD сообщений/комнат.
   - SSE broadcast по room slug.
   - Telegram bridge (sendMessage + getUpdates polling).
4. **PostgreSQL**
   - Хранение комнат, участников, сообщений.

## Потоки
### A) mini-app -> Telegram
`Frontend -> POST /api/v1/messages -> DB insert(source=web) -> Bot sendMessage -> update telegram_message_id -> SSE`

### B) Telegram -> mini-app
`Telegram group -> getUpdates -> DB insert(source=telegram) -> SSE -> Frontend render`

### C) Auth
`MiniApp -> initData -> POST /api/v1/auth/telegram -> validate hash -> upsert member`

## Почему SSE для клиента
- Для фронта нужен в основном server->client push.
- SSE проще для MVP в Nginx эксплуатации.
- Низкая стоимость поддержки в сравнении с WebSocket.

## Почему polling для Telegram на MVP
- Минимальный порог входа (без внешнего публичного webhook URL).
- Удобно для локальной разработки и тестов.
- В проде рекомендован переход на webhook + worker queue.

## Схема БД
- `rooms(id, slug, title, created_at)`
- `members(id, telegram_user_id, username, first_name, created_at)`
- `messages(id, room_id, member_id, body, source, telegram_chat_id, telegram_message_id, created_at)`

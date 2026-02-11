# Club Chat Module (MVP+Telegram Sync)

Отдельный сервис “Чат для клуба” для интеграции в Telegram Mini App (PHP-экосистема) с двусторонней синхронизацией с Telegram-группой.

## 1) Выбор стека (2–3 варианта)

### Вариант A — **FastAPI + PostgreSQL + SSE + Vanilla JS** ✅ (выбран)
- Плюсы: быстрый MVP, простая интеграция Telegram Bot API, realtime через SSE.
- Минусы: отдельный Python-стек рядом с PHP.

### Вариант B — Node.js + PostgreSQL + WebSocket
- Плюсы: mature realtime tooling.
- Минусы: выше сложность и больше boilerplate.

### Вариант C — Laravel Octane + Redis + WebSocket
- Плюсы: единый язык с основной системой.
- Минусы: медленнее старт и дороже инфраструктурно для MVP.

## 2) Что реализовано
- Backend API (`/api/v1/...`) для комнат, сообщений и auth через Telegram initData.
- Telegram bridge:
  - web -> Telegram (`sendMessage` при создании сообщения из mini-app);
  - Telegram -> web (long polling `getUpdates`, запись в БД, push по SSE).
- PostgreSQL schema + SQL migrations.
- Frontend MVP чат-интерфейс с маркером источника сообщения (`web` / `telegram`).
- Docker Compose: `postgres`, `migrate`, `backend`, `frontend`.

## 3) Быстрый запуск
```bash
cd docker
TELEGRAM_BOT_TOKEN=*** TELEGRAM_CHAT_ID=-1001234567890 docker compose up --build
```

Доступ:
- Frontend: `http://localhost:8080`
- Backend API: `http://localhost:8000`

## 4) Ключевые env переменные
- `TELEGRAM_BOT_TOKEN` — токен бота.
- `TELEGRAM_CHAT_ID` — ID группы/супергруппы клуба.
- `TELEGRAM_POLLING_ENABLED` — `true/false` (по умолчанию `true`).
- `CORS_ALLOW_ORIGINS` — список origin через запятую.

## 5) Поведение синхронизации
1. Пользователь мини-аппа отправляет сообщение -> `POST /api/v1/messages`.
2. Сообщение пишется в локальную БД и отправляется ботом в Telegram.
3. Пользователи Telegram пишут в группу.
4. Bridge-поллинг подтягивает входящие сообщения, сохраняет в БД как `source=telegram`.
5. Новые события моментально транслируются во frontend через SSE.

## 6) Ограничения MVP
- Один чат Telegram <-> одна room `general`.
- Авторизация в API пока MVP-уровня (без JWT).
- Для production лучше перевести bridge на webhook + очередь.

## 7) Деплой (VPS + Nginx + SSL)
1. Поднять VPS (Ubuntu 22.04+), установить Docker + Compose.
2. Настроить env (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, CORS).
3. Запустить `docker compose -f docker/docker-compose.yml up -d --build`.
4. Внешний Nginx как reverse proxy:
   - `chat.example.com` -> frontend;
   - `chat-api.example.com` -> backend.
5. TLS через `certbot` (Let's Encrypt).

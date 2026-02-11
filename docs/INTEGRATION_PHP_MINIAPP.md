# INTEGRATION_PHP_MINIAPP

## Цель
Интегрировать chat service в Telegram mini-app на PHP так, чтобы сообщения синхронизировались с Telegram-группой клуба в обе стороны.

## Минимальный сценарий
1. В mini-app получить `initData`.
2. Отправить `initData` на `POST /api/v1/auth/telegram`.
3. Открыть frontend чата на домене chat-сервиса.
4. Для отправки сообщений передавать `telegram_user_id` (MVP).
5. Чтение новых сообщений идёт через SSE `GET /api/v1/stream`.

## Настройки Telegram
- Добавьте бота в группу клуба.
- Выдайте боту право отправлять сообщения.
- Узнайте `chat_id` группы и задайте `TELEGRAM_CHAT_ID`.
- Убедитесь, что не настроен webhook, если используете polling.

## Рекомендуемый прод-поток
- PHP backend верифицирует initData и выдает short-lived JWT.
- Chat backend принимает JWT (без query-параметра `telegram_user_id`).
- Telegram bridge переводится на webhook + очередь обработки.

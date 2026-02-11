# LOG

## 2026-02-11
- Stage 1: определены варианты стека, выбран FastAPI + PostgreSQL + SSE.
- Stage 2: создана архитектурная документация и стартовые файлы проекта.
- Stage 3: реализованы SQL-миграции и runner для применения схемы БД.
- Stage 4: реализован backend API (auth, rooms, messages, SSE stream).
- Stage 5: реализован frontend MVP (чат UI, комнаты, отправка сообщений).
- Stage 6: подключен realtime через SSE на клиенте.
- Stage 7: обновлена документация по запуску и интеграции.
- Stage 8: добавлен docker-compose и контейнеризация backend/frontend/postgres.
- Stage 9: описан деплой на VPS с Nginx и SSL.
- Stage 10: синхронизированы LOG.md и CHANGELOG.md.
- Stage 11: добавлен Telegram bridge (двусторонняя синхронизация web <-> Telegram).
- Stage 12: расширена схема БД полями source/telegram IDs и защитой от дублей.
- Stage 13: обновлены runbook и интеграционная документация под новый поток.

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased] — 2026-02-11

### Added
- Initial project scaffolding and docs templates.
- Backend FastAPI service with Telegram initData validation and chat REST API.
- SQL migrations and migration runner for PostgreSQL schema bootstrap.
- SSE endpoint for realtime message delivery.
- Frontend MVP chat UI with rooms, message feed and message composer.
- Dockerfiles for backend/frontend and docker-compose environment with Postgres.
- Deployment guide for VPS + Nginx + SSL.
- Telegram bridge for bidirectional sync:
  - web messages are sent into Telegram via Bot API;
  - Telegram messages are ingested by polling and broadcast to web clients.
- Message source tagging (`web`/`telegram`) and deduplication by Telegram message IDs.

### Changed
- Health endpoint now reports Telegram bridge status flags.
- Frontend now auto-connects SSE and shows message source tag.

### Fixed
- Prevented duplicate imports of Telegram messages with unique constraint.

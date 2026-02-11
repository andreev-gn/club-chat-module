import logging
import time

import httpx
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import settings
from .db import SessionLocal
from .models import Member, Message, Room

logger = logging.getLogger(__name__)


class TelegramBridge:
    def __init__(self):
        self._offset = 0

    @property
    def _base(self) -> str:
        return f"https://api.telegram.org/bot{settings.telegram_bot_token}"

    def enabled(self) -> bool:
        return bool(settings.telegram_bot_token and settings.telegram_chat_id)

    def send_message(self, text: str) -> dict | None:
        if not self.enabled():
            return None
        with httpx.Client(timeout=10.0) as client:
            response = client.post(
                f"{self._base}/sendMessage",
                json={"chat_id": settings.telegram_chat_id, "text": text},
            )
            response.raise_for_status()
            payload = response.json()
            if not payload.get("ok"):
                raise RuntimeError(f"Telegram sendMessage failed: {payload}")
            return payload["result"]

    def poll_forever(self, on_message):
        if not self.enabled() or not settings.telegram_polling_enabled:
            logger.info("Telegram polling disabled")
            return

        logger.info("Telegram polling started")
        with httpx.Client(timeout=35.0) as client:
            while True:
                try:
                    response = client.get(
                        f"{self._base}/getUpdates",
                        params={
                            "timeout": 30,
                            "offset": self._offset,
                            "allowed_updates": '["message"]',
                        },
                    )
                    response.raise_for_status()
                    payload = response.json()
                    if not payload.get("ok"):
                        logger.warning("Telegram getUpdates failed: %s", payload)
                        time.sleep(2)
                        continue

                    for update in payload.get("result", []):
                        self._offset = max(self._offset, update["update_id"] + 1)
                        message = update.get("message")
                        if not message:
                            continue
                        if message.get("chat", {}).get("id") != settings.telegram_chat_id:
                            continue
                        if message.get("from", {}).get("is_bot"):
                            continue
                        text = message.get("text")
                        if not text:
                            continue
                        on_message(message)
                except Exception as exc:  # noqa: BLE001
                    logger.exception("Telegram polling error: %s", exc)
                    time.sleep(2)


def upsert_telegram_message(db: Session, telegram_message: dict, room_slug: str = "general") -> tuple[Message, Member, Room] | None:
    room = db.scalar(select(Room).where(Room.slug == room_slug))
    if not room:
        room = Room(slug=room_slug, title="Общий чат")
        db.add(room)
        db.flush()

    from_obj = telegram_message.get("from", {})
    tg_user_id = int(from_obj["id"])
    member = db.scalar(select(Member).where(Member.telegram_user_id == tg_user_id))
    if not member:
        member = Member(
            telegram_user_id=tg_user_id,
            username=from_obj.get("username"),
            first_name=from_obj.get("first_name", "Telegram User"),
        )
        db.add(member)
        db.flush()

    msg = Message(
        room_id=room.id,
        member_id=member.id,
        body=telegram_message["text"],
        source="telegram",
        telegram_chat_id=telegram_message["chat"]["id"],
        telegram_message_id=telegram_message["message_id"],
    )
    db.add(msg)
    try:
        db.commit()
        db.refresh(msg)
    except IntegrityError:
        db.rollback()
        return None
    return msg, member, room


def insert_telegram_message_with_session(telegram_message: dict, room_slug: str = "general") -> tuple[Message, Member, Room] | None:
    db = SessionLocal()
    try:
        return upsert_telegram_message(db, telegram_message, room_slug)
    finally:
        db.close()

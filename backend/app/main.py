from collections import defaultdict
from datetime import datetime, timezone
import json
import threading

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from queue import Queue
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import validate_init_data
from .config import settings
from .db import get_db
from .models import Member, Message, Room
from .schemas import AuthRequest, AuthResponse, MessageCreate, MessageOut, RoomOut
from .telegram import TelegramBridge, insert_telegram_message_with_session

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_allow_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

subscribers: dict[str, list[Queue]] = defaultdict(list)
telegram_bridge = TelegramBridge()


def to_message_out(message: Message, member: Member, room: Room) -> MessageOut:
    return MessageOut(
        id=message.id,
        room_slug=room.slug,
        member_name=member.username or member.first_name,
        body=message.body,
        source=message.source,
        created_at=message.created_at or datetime.now(timezone.utc),
    )


def broadcast(room_slug: str, payload: MessageOut) -> None:
    for q in list(subscribers[room_slug]):
        q.put(payload.model_dump(mode="json"))


def _poll_telegram_background() -> None:
    def handle_message(message: dict) -> None:
        persisted = insert_telegram_message_with_session(message, room_slug="general")
        if not persisted:
            return
        m, member, room = persisted
        broadcast(room.slug, to_message_out(m, member, room))

    telegram_bridge.poll_forever(handle_message)


@app.on_event("startup")
def startup_event() -> None:
    if settings.telegram_polling_enabled and settings.telegram_bot_token and settings.telegram_chat_id:
        thread = threading.Thread(target=_poll_telegram_background, daemon=True)
        thread.start()


@app.get("/health")
def health():
    return {
        "status": "ok",
        "telegram_bridge_enabled": bool(settings.telegram_bot_token and settings.telegram_chat_id),
        "telegram_polling_enabled": settings.telegram_polling_enabled,
    }


@app.post("/api/v1/auth/telegram", response_model=AuthResponse)
def auth_telegram(payload: AuthRequest, db: Session = Depends(get_db)):
    user = validate_init_data(payload.init_data)

    member = db.scalar(select(Member).where(Member.telegram_user_id == user.id))
    if not member:
        member = Member(
            telegram_user_id=user.id,
            username=user.username,
            first_name=user.first_name,
        )
        db.add(member)
        db.commit()
    return AuthResponse(user=user)


@app.get("/api/v1/rooms", response_model=list[RoomOut])
def list_rooms(db: Session = Depends(get_db)):
    rooms = db.scalars(select(Room).order_by(Room.id.asc())).all()
    return [RoomOut(slug=r.slug, title=r.title) for r in rooms]


@app.get("/api/v1/messages", response_model=list[MessageOut])
def list_messages(room_slug: str = Query(...), limit: int = 50, db: Session = Depends(get_db)):
    rows = db.execute(
        select(Message, Member, Room)
        .join(Member, Member.id == Message.member_id)
        .join(Room, Room.id == Message.room_id)
        .where(Room.slug == room_slug)
        .order_by(Message.id.desc())
        .limit(limit)
    ).all()
    return [to_message_out(m, member, r) for m, member, r in reversed(rows)]


@app.post("/api/v1/messages", response_model=MessageOut)
def create_message(payload: MessageCreate, telegram_user_id: int = Query(...), db: Session = Depends(get_db)):
    room = db.scalar(select(Room).where(Room.slug == payload.room_slug))
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    member = db.scalar(select(Member).where(Member.telegram_user_id == telegram_user_id))
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    message = Message(room_id=room.id, member_id=member.id, body=payload.body, source="web")
    db.add(message)
    db.commit()
    db.refresh(message)

    telegram_result = telegram_bridge.send_message(payload.body)
    if telegram_result:
        message.telegram_chat_id = telegram_result["chat"]["id"]
        message.telegram_message_id = telegram_result["message_id"]
        db.add(message)
        db.commit()
        db.refresh(message)

    outgoing = to_message_out(message, member, room)
    broadcast(room.slug, outgoing)
    return outgoing


@app.get("/api/v1/stream")
def stream(room_slug: str):
    q: Queue = Queue()
    subscribers[room_slug].append(q)

    def event_gen():
        try:
            yield "event: ping\ndata: connected\n\n"
            while True:
                data = q.get()
                yield f"event: message\ndata: {json.dumps(data)}\n\n"
        finally:
            subscribers[room_slug].remove(q)

    return StreamingResponse(event_gen(), media_type="text/event-stream")

from datetime import datetime

from pydantic import BaseModel, Field


class TelegramUser(BaseModel):
    id: int
    username: str | None = None
    first_name: str = "Guest"


class AuthRequest(BaseModel):
    init_data: str = Field(..., description="Telegram initData строка")


class AuthResponse(BaseModel):
    user: TelegramUser


class MessageCreate(BaseModel):
    room_slug: str
    body: str = Field(min_length=1, max_length=2000)


class MessageOut(BaseModel):
    id: int
    room_slug: str
    member_name: str
    body: str
    source: str
    created_at: datetime


class RoomOut(BaseModel):
    slug: str
    title: str

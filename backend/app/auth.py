import hashlib
import hmac
from urllib.parse import parse_qsl

from fastapi import HTTPException

from .config import settings
from .schemas import TelegramUser


def _build_data_check_string(init_data: str) -> tuple[str, str]:
    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="hash is required")
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    return data_check_string, received_hash


def validate_init_data(init_data: str) -> TelegramUser:
    if not settings.telegram_bot_token:
        raise HTTPException(status_code=500, detail="telegram_bot_token is not configured")

    data_check_string, received_hash = _build_data_check_string(init_data)

    secret = hmac.new(b"WebAppData", settings.telegram_bot_token.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Invalid initData signature")

    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    user_raw = parsed.get("user")
    if not user_raw:
        raise HTTPException(status_code=401, detail="user is required")

    import json

    user_obj = json.loads(user_raw)
    return TelegramUser(
        id=user_obj["id"],
        username=user_obj.get("username"),
        first_name=user_obj.get("first_name", "Guest"),
    )

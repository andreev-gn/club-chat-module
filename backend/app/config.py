from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "club-chat-module"
    database_url: str = "postgresql+psycopg://chat:chat@postgres:5432/chat_db"
    telegram_bot_token: str = ""
    telegram_chat_id: int = 0
    telegram_polling_enabled: bool = True
    cors_allow_origins: str = "*"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

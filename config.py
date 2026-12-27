import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///data/promise_keeper.db")
    DEFAULT_TIMEZONE: str = "Asia/Dhaka"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
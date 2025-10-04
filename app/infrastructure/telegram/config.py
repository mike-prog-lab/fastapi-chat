from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import BASE_SETTINGS_CONFIG


class TelegramConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TELEGRAM_BOT_", **BASE_SETTINGS_CONFIG
    )

    TOKEN: str | None = Field(default=None)

    WEBHOOK_URL: str | None = Field(default=None)

    WEBHOOK_SECRET: str | None = Field(default=None)


telegram_settings = TelegramConfig()

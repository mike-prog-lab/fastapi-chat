from enum import Enum

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import BASE_SETTINGS_CONFIG


class LoggingFormat(str, Enum):
    TEXT = "text"
    JSON = "json"


class LoggingConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LOGGING_", **BASE_SETTINGS_CONFIG)

    LEVEL: str = "INFO"
    FILE: str | None = None
    FORMAT: LoggingFormat = LoggingFormat.TEXT


logging_settings = LoggingConfig()

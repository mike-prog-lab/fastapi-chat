from pydantic_settings import BaseSettings, SettingsConfigDict

from app.constants import ROOT_DIR

BASE_SETTINGS_CONFIG = SettingsConfigDict(env_file=f"{ROOT_DIR}/.env", extra="ignore")


class Config(BaseSettings):
    """Application configuration."""

    pass


settings = Config()

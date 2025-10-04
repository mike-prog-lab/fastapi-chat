from pydantic import Field, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import BASE_SETTINGS_CONFIG


class RedisQueueConfig(BaseSettings):
    model_config = SettingsConfigDict(**BASE_SETTINGS_CONFIG, env_prefix="RQ_")

    REDIS_DSN: RedisDsn = Field(default=RedisDsn("redis://localhost:6379/0"))


rq_settings = RedisQueueConfig()

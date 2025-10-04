from pydantic import Field, MongoDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import BASE_SETTINGS_CONFIG


class MongoConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MONGO_", **BASE_SETTINGS_CONFIG)
    URI: MongoDsn = Field(default=MongoDsn("mongodb://localhost:27017"))


mongo_settings = MongoConfig()

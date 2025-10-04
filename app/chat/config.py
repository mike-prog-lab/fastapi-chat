from pydantic_settings import BaseSettings, SettingsConfigDict


class ChatConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CHAT_")

    ALLOWED_IDS: list[str] = []


chat_settings = ChatConfig()

from enum import Enum


class ChatProviderName(str, Enum):
    TELEGRAM = "telegram"


class ChatMessageRole(str, Enum):
    ASSISTANT = "assistant"
    USER = "user"
    SYSTEM = "system"

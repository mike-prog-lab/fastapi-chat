from typing import Any, Protocol

from app.chat.constants import ChatProviderName
from app.chat.context import ChatContext
from app.chat.models import ChatMessage, ChatSession, ChatUser
from app.chat.schemas import (
    ChatMessageCreateCommand,
    ChatMessageSend,
    ChatMessageValidationResult,
    ChatSessionCreateCommand,
    ChatUserCreateCommand,
)


class ChatProviderUpdateProtocol(Protocol):
    def get_update_id(self) -> str:
        pass

    def get_chat_id(self) -> str:
        pass

    def get_user_id(self) -> str:
        pass

    def get_message_id(self) -> str:
        pass

    def get_username(self) -> str:
        pass

    def get_content(self) -> str:
        pass

    def get_message(self) -> ChatMessageSend:
        pass


class ChatProviderWebhookProtocol(Protocol):
    def get_provider_name(self) -> ChatProviderName:
        pass

    def get_update(self) -> ChatProviderUpdateProtocol:
        pass


class ChatMessageValidatorProtocol(Protocol):
    async def validate(self, ctx: ChatContext) -> ChatMessageValidationResult:
        pass


class ChatMessageEnricher(Protocol):
    async def enrich(self, ctx: ChatContext) -> ChatMessage:
        pass


class ChatMessageProcessorProtocol(Protocol):
    async def process(self, ctx: ChatContext):
        pass


class ChatMessageResponseGenerator(Protocol):
    async def generate_response(
        self, msg: ChatMessageSend, ctx: ChatContext
    ) -> ChatMessageSend:
        pass


class ChatProviderServiceProtocol(Protocol):
    async def parse_webhook(
        self, payload: dict[str, Any]
    ) -> ChatProviderWebhookProtocol:
        pass

    async def send_message(self, msg: ChatMessageSend) -> ChatMessageSend:
        pass


class ChatUserStorageServiceProtocol(Protocol):
    async def get_or_store(self, command: ChatUserCreateCommand) -> ChatUser:
        pass


class ChatSessionStorageServiceProtocol(Protocol):
    async def get_or_store(self, command: ChatSessionCreateCommand) -> ChatSession:
        pass


class ChatMessageStorageServiceProtocol(Protocol):
    async def store(self, command: ChatMessageCreateCommand) -> ChatMessage:
        pass


class IncomingEntityHandlerProtocol(Protocol):
    async def handle(self, update: ChatProviderUpdateProtocol) -> None:
        pass

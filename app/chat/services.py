from typing import Any

from app.chat.constants import ChatMessageRole, ChatProviderName
from app.chat.context import ChatContext
from app.chat.exceptions import (
    ChatMessageProcessorError,
    ChatMessageSendingError,
    ChatMessageValidatorError,
)
from app.chat.models import ChatMessage, ChatSession, ChatUser
from app.chat.protocols import (
    ChatMessageProcessorProtocol,
    ChatMessageStorageServiceProtocol,
    ChatMessageValidatorProtocol,
    ChatProviderServiceProtocol,
    ChatProviderUpdateProtocol,
    ChatProviderWebhookProtocol,
    ChatSessionStorageServiceProtocol,
    ChatUserStorageServiceProtocol,
)
from app.chat.schemas import (
    ChatMessageCreateCommand,
    ChatSessionCreateCommand,
    ChatUserCreateCommand,
)


class ChatProviderRegistry:
    def __init__(self, providers: dict[str, ChatProviderServiceProtocol]):
        self.providers = providers

    def get_provider_service(
        self, name: ChatProviderName
    ) -> ChatProviderServiceProtocol:
        return self.providers[name]


class ChatFacade:
    def __init__(
        self,
        provider_registry: ChatProviderRegistry,
        user_storage: ChatUserStorageServiceProtocol,
        session_storage: ChatSessionStorageServiceProtocol,
        msg_storage: ChatMessageStorageServiceProtocol,
        msg_processors: list[ChatMessageProcessorProtocol],
        msg_validators: list[ChatMessageValidatorProtocol],
        allowed_chat_ids: list[int],
    ):
        self._provider_registry = provider_registry
        self._user_storage = user_storage
        self._session_storage = session_storage
        self._msg_storage = msg_storage
        self._msg_processors = msg_processors
        self._msg_validators = msg_validators or []
        self._allowed_chat_ids = allowed_chat_ids or []

    async def parse_provider_webhook(
        self,
        provider_name: ChatProviderName,
        webhook_payload: dict[str, Any],
    ) -> ChatProviderWebhookProtocol:
        svc = self._provider_registry.get_provider_service(provider_name)

        return await svc.parse_webhook(webhook_payload)

    async def handle_provider_update(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ) -> ChatMessage:
        if update.get_chat_id() not in self._allowed_chat_ids:
            raise ValueError(
                f"Chat must be in allowed chat ids. Allowed: {self._allowed_chat_ids}; provided: {update.get_chat_id()}"
            )

        user, session, msg = await self._store_msg(provider_name, update)

        ctx = ChatContext(
            user=user,
            session=session,
            src_msg=update.get_message(),
        )

        svc = self._provider_registry.get_provider_service(provider_name)

        for validator in self._msg_validators:
            validator_result = await validator.validate(ctx)

            if not validator_result.is_valid:
                raise ChatMessageValidatorError(validator_result.validation_message)

        for processor in self._msg_processors:
            try:
                ctx = await processor.process(ctx)
            except Exception as e:
                raise ChatMessageProcessorError(
                    f"Internal error in {type(processor).__name__} processor"
                ) from e

        if ctx.should_send:
            if not ctx.send_msg:
                raise ChatMessageSendingError(
                    "Ctx stated to send a message but message is missing"
                )

            await svc.send_message(ctx.send_msg)

        return msg

    async def _store_msg(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ) -> tuple[ChatUser, ChatSession, ChatMessage]:
        user = await self._user_storage.get_or_store(
            ChatUserCreateCommand(
                chat_provider_name=provider_name,
                external_user_id=update.get_user_id(),
                primary_username=None,
                is_active=False,
            )
        )

        session = await self._session_storage.get_or_store(
            ChatSessionCreateCommand(
                provider=provider_name,
                external_chat_id=update.get_chat_id(),
                user_ref=user.id,
                is_active=False,
            )
        )

        msg = await self._msg_storage.store(
            ChatMessageCreateCommand(
                session_id=session.id,
                user_ref=user.id,
                content=update.get_content(),
                role=ChatMessageRole.USER,
            )
        )

        return user, session, msg

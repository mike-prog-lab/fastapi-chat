from telegram import Update
from telegram.ext import ContextTypes

from app.chat.chat_interactions.handlers import IncomingMessageRouter
from app.chat.constants import ChatMessageRole, ChatProviderName
from app.chat.protocols import (
    ChatProviderUpdateProtocol,
    ChatProviderWebhookProtocol,
    IncomingEntityHandlerProtocol,
)
from app.chat.schemas import ChatMessageSend


class TelegramProviderUpdate(ChatProviderUpdateProtocol):
    def __init__(self, update: Update):
        self._update = update

    def get_update_id(self) -> str:
        return str(self._update.update_id)

    def get_chat_id(self) -> str:
        return str(self._update.effective_chat.id)

    def get_user_id(self) -> str:
        return str(self._update.effective_user.id)

    def get_message_id(self) -> str:
        return str(self._update.effective_message.message_id)

    def get_username(self) -> str:
        return str(self._update.effective_user.username)

    def get_content(self) -> str:
        return str(self._update.effective_message.text)

    def get_message(self) -> ChatMessageSend:
        return ChatMessageSend(
            external_chat_id=self.get_chat_id(),
            content=self.get_content(),
            role=ChatMessageRole.USER,
        )


class TelegramMessageAdapter(IncomingEntityHandlerProtocol):
    """
    Adapter for handling incoming messages specifically from Telegram.

    This class implements the IncomingEntityHandlerProtocol and is designed
    to process updates from Telegram providers by routing them through the
    assigned incoming message router. It ensures Telegram-specific updates
    are adapted into a common structure used by the system.

    Attributes:
        router (IncomingMessageRouter): The router responsible for processing
        incoming provider updates.

    Methods:
        handle(update: ChatProviderUpdateProtocol) -> None:
            Processes and routes the given Telegram-specific update via the
            incoming message router.
        handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
            Converts a raw Telegram update to a provider update and then routes
            it via the incoming message router.
    """

    def __init__(self, router: IncomingMessageRouter):
        self._router = router

    async def handle(self, update: ChatProviderUpdateProtocol) -> None:
        # Adapter knows it's Telegram - passes provider name to router
        await self._router.route(
            provider_name=ChatProviderName.TELEGRAM,
            update=update,
        )

    async def handle_message(
        self, update: Update, context: "ContextTypes.DEFAULT_TYPE"
    ):
        provider_update = TelegramProviderUpdate(update)
        await self.handle(provider_update)


class TelegramProviderWebhookAdapter(ChatProviderWebhookProtocol):
    def __init__(self, update: Update):
        self._update = update

    def get_provider_name(self) -> ChatProviderName:
        return ChatProviderName.TELEGRAM

    def get_update(self) -> ChatProviderUpdateProtocol:
        return TelegramProviderUpdate(self._update)

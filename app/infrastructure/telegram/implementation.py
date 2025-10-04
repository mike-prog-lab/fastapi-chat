from typing import Any

from telegram import Update
from telegram.error import TelegramError

from app.chat.protocols import ChatProviderServiceProtocol, ChatProviderWebhookProtocol
from app.chat.schemas import ChatMessageSend
from app.infrastructure.telegram.adapters import TelegramProviderWebhookAdapter
from app.infrastructure.telegram.bot.service import TelegramBotService
from app.infrastructure.telegram.exceptions import SendMessageError


class TelegramChatProviderService(ChatProviderServiceProtocol):
    def __init__(self, bot: TelegramBotService):
        self.telegram = bot

    async def parse_webhook(
        self, payload: dict[str, Any]
    ) -> ChatProviderWebhookProtocol:
        update = Update.de_json(payload)

        return TelegramProviderWebhookAdapter(update)

    async def send_message(self, msg: ChatMessageSend) -> ChatMessageSend:
        try:
            await self.telegram.bot.send_message(
                chat_id=msg.external_chat_id,
                text=msg.content,
            )
        except TelegramError as e:
            raise SendMessageError(f"Failed to send message in telegram: {e}") from e

        return msg

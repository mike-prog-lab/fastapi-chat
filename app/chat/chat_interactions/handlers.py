"""
Chat message handlers - provider-agnostic business logic layer.

Handlers orchestrate the flow between providers, storage, and message processors (AI agents, validators, etc.).
They work with domain objects (ChatMessage, ChatSession) rather than provider-specific models.
"""

from loguru import logger

from app.chat.chat_interactions.commands import IncomingCommand
from app.chat.constants import ChatProviderName
from app.chat.protocols import (
    ChatProviderUpdateProtocol,
)
from app.chat.services import ChatFacade


class IncomingCommandRegistry:
    def __init__(self, commands: dict[str, IncomingCommand]):
        self.commands = commands

    def get_command(self, name: str) -> IncomingCommand | None:
        return self.commands.get(name)


class IncomingCommandName(str):
    pass


class IncomingCommandHandler:
    """Handles incoming commands from any chat provider."""

    def __init__(self, registry: IncomingCommandRegistry):
        self.registry = registry

    async def handle(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ) -> None:
        command = self.registry.get_command(
            self._parse_command_from_content(update.get_content())
        )

        if not command:
            raise ValueError(f"Unknown command: {update.get_content()}")

        try:
            await command.execute(provider_name, update)
        except Exception as e:
            logger.critical(
                f"Failed to execute command: {update.get_content()}. Error: {e}"
            )

    @classmethod
    def _parse_command_from_content(cls, content: str) -> IncomingCommandName:
        return IncomingCommandName(content.replace("/", "", 1))

    @classmethod
    def is_command(cls, content: str) -> bool:
        return content.strip().startswith("/")


class IncomingMessageHandler:
    """Handles incoming messages from any chat provider."""

    def __init__(
        self,
        chat_service: ChatFacade,
    ):
        self.chat_service = chat_service

    async def handle(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ):
        try:
            await self.chat_service.handle_provider_update(
                provider_name,
                update,
            )
        except Exception as e:
            logger.critical(f"Error handling incoming message: {e}")


class IncomingMessageRouter:
    """Routes incoming updates to appropriate handlers (commands vs regular messages)."""

    def __init__(
        self,
        message_handler: IncomingMessageHandler,
        command_handler: IncomingCommandHandler,
    ):
        self._message_handler = message_handler
        self._command_handler = command_handler

    async def route(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ) -> None:
        """
        Route update to command or message handler.
        """

        # Check if it's a command
        if self._command_handler.is_command(update.get_content()):
            await self._command_handler.handle(provider_name, update)
            return None

        # Regular message - process through a full pipeline
        await self._message_handler.handle(provider_name, update)

        return None

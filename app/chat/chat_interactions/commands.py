from abc import ABC, abstractmethod

from dependency_injector.wiring import inject
from loguru import logger

from app.chat.constants import ChatMessageRole, ChatProviderName
from app.chat.protocols import ChatProviderUpdateProtocol
from app.chat.schemas import ChatMessageSend
from app.chat.services import ChatProviderRegistry


class IncomingCommand(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def execute(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ):
        pass


class StartIncomingCommand(IncomingCommand):
    def __init__(self):
        super().__init__()

    @property
    def name(self) -> str:
        return "start"

    async def execute(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ):
        logger.info(f"Received start command from {update.get_user_id()}")


class HelpIncomingCommand(IncomingCommand):
    @inject
    def __init__(self, provider_registry: ChatProviderRegistry):
        super().__init__()

        self._provider_registry = provider_registry

    @property
    def name(self) -> str:
        return "help"

    async def execute(
        self, provider_name: ChatProviderName, update: ChatProviderUpdateProtocol
    ):
        await self._provider_registry.get_provider_service(provider_name).send_message(
            ChatMessageSend(
                external_chat_id=update.get_chat_id(),
                content=f"Available commands: {self.name}",
                role=ChatMessageRole.USER,
            )
        )

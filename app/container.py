from dependency_injector import containers, providers

from app.chat.chat_interactions.commands import (
    HelpIncomingCommand,
    StartIncomingCommand,
)
from app.chat.chat_interactions.handlers import (
    IncomingCommandHandler,
    IncomingCommandRegistry,
)
from app.chat.config import chat_settings
from app.chat.constants import ChatProviderName
from app.chat.services import ChatFacade, ChatProviderRegistry
from app.infrastructure.mongodb.implementation import MongodbChatUserStorageService
from app.infrastructure.telegram.bot.service import TelegramBotService
from app.infrastructure.telegram.config import telegram_settings
from app.infrastructure.telegram.implementation import TelegramChatProviderService


class ApplicationContainer(containers.DeclarativeContainer):
    telegram_bot = providers.Singleton(
        TelegramBotService,
        token=telegram_settings.TOKEN,
        webhook_url=telegram_settings.WEBHOOK_URL,
    )

    telegram_chat_provider_svc = providers.Singleton(
        TelegramChatProviderService, bot=telegram_bot
    )

    provider_registry = providers.Singleton(
        ChatProviderRegistry,
        providers=providers.Dict(
            {
                ChatProviderName.TELEGRAM: telegram_chat_provider_svc,
            }
        ),
    )

    user_storage = providers.Singleton(MongodbChatUserStorageService)
    session_storage = providers.Singleton(MongodbChatUserStorageService)
    msg_storage = providers.Singleton(MongodbChatUserStorageService)

    chat_facade = providers.Singleton(
        ChatFacade,
        provider_registry=provider_registry,
        user_storage=user_storage,
        session_storage=session_storage,
        msg_storage=msg_storage,
        msg_processors=[],
        msg_validators=[],
        allowed_chat_ids=chat_settings.ALLOWED_IDS,
    )

    start_command = providers.Singleton(StartIncomingCommand)
    help_command = providers.Singleton(
        HelpIncomingCommand, provider_registry=provider_registry
    )

    incoming_command_registry = providers.Singleton(
        IncomingCommandRegistry,
        commands=providers.Dict(
            start=start_command,
            help=help_command,
        ),
    )

    incoming_message_handler = providers.Factory(
        IncomingCommandHandler, registry=incoming_command_registry
    )
    incoming_command_handler = providers.Factory(
        IncomingCommandHandler, registry=incoming_command_registry
    )

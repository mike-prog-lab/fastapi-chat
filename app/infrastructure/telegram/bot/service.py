import asyncio
import contextlib
import logging

from telegram import Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
)

logger = logging.getLogger(__name__)


class TelegramBotService:
    def __init__(
        self,
        token: str,
        webhook_url: str | None = None,
        webhook_secret: str | None = None,
    ):
        self._initialized: bool = False
        self._token: str = token
        self._webhook_url: str | None = webhook_url
        self._webhook_secret: str | None = webhook_secret
        self.bot = Bot(token=self._token)
        self.app: Application = Application.builder().token(self._token).build()

    async def initialize(self):
        """Initialize the application asynchronously"""
        try:
            if not self._initialized:
                await self.bot.initialize()
                await self.app.initialize()

                self._initialized = True
        except Exception as e:
            logger.error(f"Failed to initialize Telegram bot: {e}")
            raise RuntimeError from e

    async def get_app(self) -> Application:
        """Get the initialized application instance for webhook mode"""
        await self.initialize()

        return self.app

    def add_commands(self, *commands: CommandHandler):
        """Add a command handler to the application"""
        self.app.add_handlers(commands)

    def add_handlers(self, *handlers: MessageHandler):
        self.app.add_handlers(handlers)

    async def run_polling(self):
        await self.initialize()
        await self.app.start()
        await self.app.updater.start_polling()

        try:
            await asyncio.Future()
        except asyncio.CancelledError:
            logger.info("Bot shutting down due to cancellation.")
            await self.shutdown()
            pass

    async def setup_webhook(self):
        """Setup webhook for production"""
        # Set up webhook with secret _token if available
        if self._webhook_secret:
            await self.bot.set_webhook(
                url=self._webhook_url, secret_token=self._webhook_secret
            )
            logger.info(f"Webhook set up with secret token at {self._webhook_url}")
        else:
            await self.bot.set_webhook(url=self._webhook_url)
            logger.warning(
                f"Webhook set up WITHOUT secret token at {self._webhook_url}. This is not secure for production!"
            )

    async def remove_webhook(self):
        """Remove webhook"""
        await self.bot.delete_webhook(drop_pending_updates=True)
        logger.info("Webhook removed.")

    async def shutdown(self):
        with contextlib.suppress(Exception):
            await self.app.stop()
        with contextlib.suppress(Exception):
            await self.app.shutdown()

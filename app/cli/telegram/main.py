import asyncio
import subprocess
import sys
import time
from pathlib import Path

import typer
from loguru import logger
from telegram.ext import MessageHandler, filters
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from app.chat.chat_interactions.handlers import (
    IncomingMessageRouter,
)
from app.chat.models import ChatMessage, ChatSession, ChatUser
from app.container import ApplicationContainer
from app.infrastructure.mongodb.client import init_mongo_client
from app.infrastructure.telegram.adapters import TelegramMessageAdapter

cli_telegram_app = typer.Typer(help="Telegram webhook management commands")


class BotReloader(FileSystemEventHandler):
    def __init__(self, script_path: str, command: str):
        self.script_path = script_path
        self.command = command
        self.process = None
        self.restart_pending = False
        self.start_bot()

    def start_bot(self):
        """Start or restart the bot"""
        if self.process:
            logger.info("Stopping bot...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Process didn't stop gracefully, killing...")
                self.process.kill()
                self.process.wait()

        logger.info("Starting bot...")
        # Run the CLI command
        self.process = subprocess.Popen(
            [sys.executable, self.script_path, "telegram", self.command],
            stdout=sys.stdout,
            stderr=sys.stderr,
        )
        self.restart_pending = False

    def on_modified(self, event):
        """Called when a file is modified"""
        # Ignore non-Python files and __pycache__
        if not event.src_path.endswith(".py") or "__pycache__" in event.src_path:
            return

        # Debounce: prevent multiple rapid restarts
        if not self.restart_pending:
            self.restart_pending = True
            logger.info(f"Detected change in {event.src_path}")
            time.sleep(1)  # Wait for file to be fully written and other changes
            self.start_bot()


async def run_bot():
    """Core bot running logic extracted for reusability"""
    container = ApplicationContainer()
    container.wire(modules=[__name__])

    logger.info("Initializing application...")

    # 1. Initialize Telegram bot service
    bot_service = container.telegram_bot()

    # 2. Create an application layer (inject dependencies)
    message_handler = container.incoming_message_handler()
    command_handler = container.incoming_command_handler()
    router = IncomingMessageRouter(message_handler, command_handler)

    # 3. Create infrastructure adapter, inject application component
    adapter = TelegramMessageAdapter(router)

    # 4. Register Telegram handlers
    # TODO: consider moving to separate commands and handlers? Should we remove router logic?
    bot_service.add_handlers(
        MessageHandler(filters.TEXT & filters.COMMAND, adapter.handle_message)
    )

    logger.info("Initializing MongoDB client...")
    await init_mongo_client([ChatUser, ChatSession, ChatMessage])

    logger.info("Running Telegram bot in polling mode...")
    await bot_service.run_polling()


@cli_telegram_app.command("setup_webhook")
def create_webhook():
    container = ApplicationContainer()

    async def enable_webhook():
        svc = container.telegram_bot()
        await svc.setup_webhook()

    asyncio.run(enable_webhook())


@cli_telegram_app.command("pull")
def pull(
    watch: bool = typer.Option(
        False,
        "--watch",
        "-w",
        help="Watch for file changes and auto-reload the bot",
    ),
    watch_dir: str = typer.Option(
        ".",
        "--watch-dir",
        help="Directory to watch for changes (default: current directory)",
    ),
):
    """Run the Telegram bot in polling mode"""

    if watch:
        logger.info(
            f"Starting bot with file watching enabled (watching: {watch_dir})..."
        )

        # Get the path to the current script
        script_path = sys.argv[0]

        # Create the reloader
        event_handler = BotReloader(script_path, "pull")

        # Set up the observer
        observer = Observer()
        observer.schedule(event_handler, watch_dir, recursive=True)
        observer.start()

        logger.info(f"Watching {Path(watch_dir).absolute()} for changes...")
        logger.info("Press Ctrl+C to stop")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            observer.stop()
            if event_handler.process:
                event_handler.process.terminate()
                try:
                    event_handler.process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    event_handler.process.kill()

        observer.join()
    else:
        # Normal mode without watching
        asyncio.run(run_bot())


@cli_telegram_app.command("pull-watch")
def pull_watch(
    watch_dir: str = typer.Option(
        ".",
        "--dir",
        help="Directory to watch for changes",
    ),
):
    """
    Run the Telegram bot with auto-reload on file changes.
    This is a shorthand for: pull --watch
    """
    pull(watch=True, watch_dir=watch_dir)

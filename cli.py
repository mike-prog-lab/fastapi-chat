import typer

from app.cli.telegram.main import cli_telegram_app
from app.core.logging.config import logging_settings
from app.core.logging.main import setup_logging

app = typer.Typer()

if __name__ == "__main__":
    setup_logging(
        level=logging_settings.LEVEL,
        log_file=logging_settings.FILE,
        log_format=logging_settings.FORMAT,
    )

    app.add_typer(cli_telegram_app, name="telegram")

    app()

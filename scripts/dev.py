#!/usr/bin/env python3
import subprocess
import sys


def run_tests():
    """Run the test suite with coverage."""
    subprocess.run(
        ["pytest", "--cov=app", "--cov-report=html", "--cov-report=term-missing", "-v"]
    )


def lint():
    """Run linting and formatting."""
    subprocess.run(["ruff", "check", ".", "--fix"])
    subprocess.run(["ruff", "format", "."])
    subprocess.run(["mypy", "app/"])


def dev_server():
    """Start development server."""
    subprocess.run(
        ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
    )


def dev_telegram_bot():
    """Start development server."""
    subprocess.run(
        [
            "python",
            "./app/telegram/bot/main.py",
            "--reload",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
        ]
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "test":
            run_tests()
        elif command == "lint":
            lint()
        elif command == "dev":
            dev_server()
        elif command == "telegram_bot":
            dev_telegram_bot()

    else:
        print("Usage: python scripts/dev.py [test|lint|dev|telegram_bot]")

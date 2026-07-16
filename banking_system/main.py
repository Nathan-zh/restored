#!/usr/bin/env python3
"""Entry point for the Banking System OOP mini-project."""

from __future__ import annotations

from pathlib import Path

from bank.cli import BankingCLI
from bank.logger_config import setup_logging
from bank.services import Bank
from bank.storage import JSONStorage


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_FILE = PROJECT_ROOT / "data" / "bank_data.json"
LOG_DIR = PROJECT_ROOT / "logs"


def main() -> None:
    """Initialize dependencies and run the CLI."""
    logger = setup_logging(LOG_DIR)
    storage = JSONStorage(DATA_FILE)
    bank = Bank.from_storage(storage)

    cli = BankingCLI(bank=bank, logger=logger)
    cli.run()


if __name__ == "__main__":
    main()

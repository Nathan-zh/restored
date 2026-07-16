"""JSON storage layer for banking system persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JSONStorage:
    """Read and write structured banking data to JSON files."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict[str, list[dict[str, Any]]]:
        """Load persisted data from disk or return an empty baseline structure."""
        if not self.file_path.exists():
            return self.empty_data()

        with self.file_path.open("r", encoding="utf-8") as source:
            data = json.load(source)

        base = self.empty_data()
        base.update(data)
        return base

    def save(self, data: dict[str, list[dict[str, Any]]]) -> None:
        """Save full banking dataset to disk."""
        with self.file_path.open("w", encoding="utf-8") as target:
            json.dump(data, target, indent=2)

    @staticmethod
    def empty_data() -> dict[str, list[dict[str, Any]]]:
        """Return an empty data structure for the application."""
        return {
            "customers": [],
            "employees": [],
            "accounts": [],
            "loans": [],
            "credit_cards": [],
        }

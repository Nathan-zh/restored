#!/usr/bin/env python3
"""Analyze Airflow logs and report ERROR entries."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable


def analyze_file(file_path: Path) -> tuple[int, list[str]]:
    """Return (error_count, error_lines) for one log file."""
    error_lines: list[str] = []

    # Airflow entries are single lines with level tokens like " ERROR - ".
    with file_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if " ERROR - " in line:
                error_lines.append(line.rstrip("\n"))

    return len(error_lines), error_lines


def iter_log_files(root_dir: Path) -> Iterable[Path]:
    """Yield all .log files recursively under root_dir."""
    return root_dir.rglob("*.log")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze Airflow logs and print total error count with details."
    )
    parser.add_argument(
        "log_dir",
        type=Path,
        help="Root directory containing Airflow logs (searched recursively for *.log files)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    log_dir: Path = args.log_dir.expanduser().resolve()

    if not log_dir.exists():
        print(f"Error: directory does not exist: {log_dir}")
        return 1
    if not log_dir.is_dir():
        print(f"Error: path is not a directory: {log_dir}")
        return 1

    total_errors = 0
    all_error_lines: list[str] = []

    for log_file in sorted(iter_log_files(log_dir)):
        count, cur_list = analyze_file(log_file)
        total_errors += count
        all_error_lines.extend(cur_list)

    print(f"Total number of errors: {total_errors}")
    print("Here are all the errors:")
    print()
    for line in all_error_lines:
        print(line)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

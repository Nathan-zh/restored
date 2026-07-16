#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <log_root_dir> [output_file]" >&2
  exit 1
fi

LOG_ROOT="$1"
OUT_FILE="${2:-$PWD/log_analyzer_run.log}"

python3 "$PWD/log_analyzer.py" "$LOG_ROOT" | tee "$OUT_FILE"

echo "Saved command output to $OUT_FILE"

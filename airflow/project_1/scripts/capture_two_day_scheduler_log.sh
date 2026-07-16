#!/usr/bin/env bash
set -euo pipefail

export AIRFLOW_HOME="${AIRFLOW_HOME:-$PWD/.airflow}"
mkdir -p "$AIRFLOW_HOME/logs"

OUT_FILE="${1:-$PWD/scheduler_success.log}"
START_TS="$(date '+%Y-%m-%d %H:%M:%S')"

{
  echo "=== Scheduler log capture started at ${START_TS} ==="
  echo "Source log: $AIRFLOW_HOME/logs/scheduler.log"
  echo ""
  echo "Tip: keep scheduler running for at least two weekdays before final capture."
  echo ""
  tail -n 400 "$AIRFLOW_HOME/logs/scheduler.log"
} > "$OUT_FILE"

echo "Wrote scheduler snapshot to $OUT_FILE"

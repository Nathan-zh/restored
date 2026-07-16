#!/usr/bin/env bash
set -euo pipefail

# This script assumes Redis and Postgres are already running and reachable.
export AIRFLOW_HOME="${AIRFLOW_HOME:-$PWD/.airflow}"
export AIRFLOW__CORE__EXECUTOR="CeleryExecutor"
export AIRFLOW__CORE__LOAD_EXAMPLES="False"
export AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="${AIRFLOW__DATABASE__SQL_ALCHEMY_CONN:-postgresql+psycopg2://airflow:airflow@localhost:5432/airflow}"
export AIRFLOW__CELERY__RESULT_BACKEND="${AIRFLOW__CELERY__RESULT_BACKEND:-db+postgresql://airflow:airflow@localhost:5432/airflow}"
export AIRFLOW__CELERY__BROKER_URL="${AIRFLOW__CELERY__BROKER_URL:-redis://localhost:6379/0}"

mkdir -p "$AIRFLOW_HOME/logs"

airflow db migrate
airflow users create \
  --username admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com \
  --password admin >/dev/null 2>&1 || true

nohup airflow celery worker >"$AIRFLOW_HOME/logs/celery_worker.log" 2>&1 &
nohup airflow scheduler >"$AIRFLOW_HOME/logs/scheduler.log" 2>&1 &
nohup airflow webserver --port 8080 >"$AIRFLOW_HOME/logs/webserver.log" 2>&1 &

echo "Airflow Celery services started"
echo "AIRFLOW_HOME=$AIRFLOW_HOME"
echo "Scheduler log: $AIRFLOW_HOME/logs/scheduler.log"

# Airflow Mini-Project 1: DAG Scheduling (marketvol)

This project implements an Apache Airflow DAG named `marketvol` that:
- runs at 6:00 PM every weekday (Mon-Fri)
- downloads 1-minute stock data for AAPL and TSLA in parallel (`t1`, `t2`)
- stages data to a shared query location in parallel (`t3`, `t4`)
- optionally uploads files into HDFS if `hdfs` CLI is available
- runs a custom aggregation query after both stage tasks complete (`t5`)

## Project Structure

- `dags/marketvol.py`: DAG implementation with tasks `t0` to `t5`
- `scripts/run_airflow_celery.sh`: starts Airflow services with Celery Executor
- `scripts/capture_two_day_scheduler_log.sh`: extracts scheduler log snapshot for submission
- `requirements.txt`: Python dependencies

## Prerequisites

1. Python 3.10+
2. Apache Airflow installed (or install from `requirements.txt`)
3. Redis and Postgres running for Celery Executor
4. Optional: HDFS CLI (`hdfs`) available on PATH

## Install Dependencies

```bash
cd /Users/pl6n812/Desktop/airflow/project_1
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Configure Airflow (Celery Executor)

The script uses these defaults (override with env vars if needed):
- DB: `postgresql+psycopg2://airflow:airflow@localhost:5432/airflow`
- Broker: `redis://localhost:6379/0`
- Result backend: `db+postgresql://airflow:airflow@localhost:5432/airflow`

Start Airflow services:

```bash
cd /Users/pl6n812/Desktop/airflow/project_1
./scripts/run_airflow_celery.sh
```

Open UI:
- http://localhost:8080
- Username: `admin`
- Password: `admin`

## DAG Details

DAG name: `marketvol`

Schedule:
- Cron: `0 18 * * 1-5`
- Start date: `2026-07-13 18:00`
- Retries: 2
- Retry delay: 5 minutes

Task flow:

```text
t0 -> [t1, t2]
t1 -> t3
t2 -> t4
[t3, t4] -> t5
```

## Verify DAG and Run

List DAGs:

```bash
airflow dags list | grep marketvol
```

Manual test for one date:

```bash
airflow dags test marketvol 2026-07-13
```

Expected outputs after run:
- `/tmp/marketvol/2026-07-13/AAPL.csv`
- `/tmp/marketvol/2026-07-13/TSLA.csv`
- `/tmp/marketvol/2026-07-13/summary.csv`

## Run Scheduler For At Least Two Days

1. Keep scheduler running for two weekdays:

```bash
airflow scheduler
```

2. Capture scheduler log snapshot for submission:

```bash
cd /Users/pl6n812/Desktop/airflow/project_1
./scripts/capture_two_day_scheduler_log.sh scheduler_success.log
```

## Submission Checklist

- Python code: `dags/marketvol.py`
- Shell scripts:
  - `scripts/run_airflow_celery.sh`
  - `scripts/capture_two_day_scheduler_log.sh`
- README: this file
- Scheduler execution log: `scheduler_success.log`

## Notes

- If HDFS is available, `t3`/`t4` also push files to `/tmp/marketvol/<ds>/` in HDFS.
- If HDFS is not available, the DAG still completes using local staging under `/tmp/marketvol/<ds>/`.

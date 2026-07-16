from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator

BASE_DOWNLOAD_DIR = Path("/tmp/data")
QUERY_DIR_BASE = Path("/tmp/marketvol")


def download_symbol(symbol: str, ds: str) -> None:
    """Download one-minute OHLCV data for the execution date and save as CSV."""
    download_dir = BASE_DOWNLOAD_DIR / ds
    download_dir.mkdir(parents=True, exist_ok=True)

    start_dt = datetime.strptime(ds, "%Y-%m-%d")
    end_dt = start_dt + timedelta(days=1)

    df = yf.download(
        symbol,
        start=start_dt.strftime("%Y-%m-%d"),
        end=end_dt.strftime("%Y-%m-%d"),
        interval="1m",
        auto_adjust=False,
        progress=False,
        threads=False,
    )

    if df.empty:
        raise ValueError(f"No data returned for {symbol} on {ds}")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.reset_index()
    normalized = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
    df.columns = normalized

    rename_map = {
        "datetime": "date_time",
        "date": "date_time",
        "adj_close": "adj_close",
    }
    df = df.rename(columns=rename_map)

    required_columns = ["date_time", "open", "high", "low", "close", "adj_close", "volume"]
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns for {symbol}: {missing}")

    out_file = download_dir / f"{symbol}.csv"
    df[required_columns].to_csv(out_file, index=False, header=False)


def run_query(ds: str) -> None:
    """Run a simple aggregate query for both symbols and persist the summary."""
    data_dir = QUERY_DIR_BASE / ds
    columns = ["date_time", "open", "high", "low", "close", "adj_close", "volume"]

    summaries = []
    for symbol in ("AAPL", "TSLA"):
        file_path = data_dir / f"{symbol}.csv"
        df = pd.read_csv(file_path, names=columns)
        summaries.append(
            {
                "symbol": symbol,
                "rows": int(len(df)),
                "avg_close": float(df["close"].mean()),
                "max_high": float(df["high"].max()),
                "min_low": float(df["low"].min()),
                "total_volume": float(df["volume"].sum()),
            }
        )

    summary_df = pd.DataFrame(summaries)
    summary_file = data_dir / "summary.csv"
    summary_df.to_csv(summary_file, index=False)

    print(summary_df.to_string(index=False))


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


dag = DAG(
    dag_id="marketvol",
    default_args=default_args,
    description="Download minute-level AAPL/TSLA data, stage it, and run a query",
    start_date=datetime(2026, 7, 13, 18, 0),
    schedule="0 18 * * 1-5",
    catchup=False,
)


t0 = BashOperator(
    task_id="t0",
    bash_command="mkdir -p /tmp/data/{{ ds }} /tmp/marketvol/{{ ds }}",
    dag=dag,
)


t1 = PythonOperator(
    task_id="t1",
    python_callable=download_symbol,
    op_kwargs={"symbol": "AAPL", "ds": "{{ ds }}"},
    dag=dag,
)


t2 = PythonOperator(
    task_id="t2",
    python_callable=download_symbol,
    op_kwargs={"symbol": "TSLA", "ds": "{{ ds }}"},
    dag=dag,
)


t3 = BashOperator(
    task_id="t3",
    bash_command="""
set -euo pipefail
SRC=\"/tmp/data/{{ ds }}/AAPL.csv\"
DST_DIR=\"/tmp/marketvol/{{ ds }}\"
mkdir -p \"${DST_DIR}\"
mv \"${SRC}\" \"${DST_DIR}/AAPL.csv\"
if command -v hdfs >/dev/null 2>&1; then
  hdfs dfs -mkdir -p /tmp/marketvol/{{ ds }}
  hdfs dfs -put -f \"${DST_DIR}/AAPL.csv\" /tmp/marketvol/{{ ds }}/AAPL.csv
fi
""",
    dag=dag,
)


t4 = BashOperator(
    task_id="t4",
    bash_command="""
set -euo pipefail
SRC=\"/tmp/data/{{ ds }}/TSLA.csv\"
DST_DIR=\"/tmp/marketvol/{{ ds }}\"
mkdir -p \"${DST_DIR}\"
mv \"${SRC}\" \"${DST_DIR}/TSLA.csv\"
if command -v hdfs >/dev/null 2>&1; then
  hdfs dfs -mkdir -p /tmp/marketvol/{{ ds }}
  hdfs dfs -put -f \"${DST_DIR}/TSLA.csv\" /tmp/marketvol/{{ ds }}/TSLA.csv
fi
""",
    dag=dag,
)


t5 = PythonOperator(
    task_id="t5",
    python_callable=run_query,
    op_kwargs={"ds": "{{ ds }}"},
    dag=dag,
)


t0 >> [t1, t2]
t1 >> t3
t2 >> t4
[t3, t4] >> t5

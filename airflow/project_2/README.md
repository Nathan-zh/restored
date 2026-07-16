# Airflow Mini Project 2: Log Analyzer

This project contains a Python log analyzer that recursively scans Airflow logs and reports:
- total count of error messages
- detailed content of each error entry

## Project Structure

- `log_analyzer.py`: Python application with required `analyze_file` method
- `scripts/run_log_analyzer.sh`: shell script to run analyzer and capture command output
- `sample_logs/`: sample Airflow-like logs for local verification

## Requirements

- Python 3.8+

## Usage

Run directly:

```bash
cd /Users/pl6n812/Desktop/airflow/project_2
python3 log_analyzer.py <log_root_dir>
```

Example with sample logs:

```bash
python3 log_analyzer.py /Users/pl6n812/Desktop/airflow/project_2/sample_logs/marketvol
```

Run via helper shell script and save output log:

```bash
cd /Users/pl6n812/Desktop/airflow/project_2
./scripts/run_log_analyzer.sh /Users/pl6n812/Desktop/airflow/project_2/sample_logs/marketvol log_analyzer_run.log
```

## Expected Output Format

```text
Total number of errors: <N>
Here are all the errors:

[YYYY-mm-dd HH:MM:SS,mmm] {...} ERROR - ...
...
```

## How to Use with Real Airflow Logs

1. Locate `base_log_folder` in your Airflow config (usually `~/airflow/airflow.cfg`).
2. Run:

```bash
python3 log_analyzer.py <base_log_folder>/<your_dag_name>
```

Example:

```bash
python3 log_analyzer.py ~/airflow/logs/marketvol
```

## Submission Checklist

- Python code: `log_analyzer.py`
- Shell script: `scripts/run_log_analyzer.sh`
- README: this file
- Successful command output log file: `log_analyzer_run.log`

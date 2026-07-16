# Data Pipeline Mini Project - Event Ticket System

This project implements a Python + MySQL data pipeline for ticket sales.
It covers:
- Creating the `sales` table using SQL DDL.
- Loading third-party CSV sales records into MySQL.
- Querying and displaying the most popular tickets in the past month.

## Project Files

- `schema.sql`: DDL to create the `sales` table.
- `pipeline.py`: End-to-end pipeline script.
- `.env.example`: Example environment configuration.
- `requirements.txt`: Python dependencies.

## Prerequisites

1. Python 3.9+
2. MySQL server accessible from your machine
3. A target MySQL database already created (for example: `ticket_system`)

## Setup

1. Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure database environment variables:

```bash
cp .env.example .env
# edit .env values for your MySQL instance
set -a; source .env; set +a
```

3. Place your vendor CSV file in the project (example path: `data/third_party_sales.csv`).

## CSV Schema

The CSV file must include headers matching the table schema exactly:

- `ticket_id` (INT)
- `trans_date` (INT, expected format `YYYYMMDD`)
- `event_id` (INT)
- `event_name` (VARCHAR(50))
- `event_date` (DATE, expected format `YYYY-MM-DD`)
- `event_type` (VARCHAR(10))
- `event_city` (VARCHAR(20))
- `customer_id` (INT)
- `price` (DECIMAL)
- `num_tickets` (INT)

## Run the Pipeline

Create/verify the table, load the CSV, and print top 3 popular events:

```bash
python3 pipeline.py \
  --create-table \
  --ddl-file schema.sql \
  --csv-file data/third_party_sales.csv \
  --top-n 3
```

You can also pass DB settings as CLI flags (instead of env vars):

```bash
python3 pipeline.py \
  --db-host localhost \
  --db-port 3306 \
  --db-user your_mysql_user \
  --db-password your_mysql_password \
  --db-name ticket_system \
  --create-table \
  --csv-file data/third_party_sales.csv
```

## Expected Output Format

```text
Sales table created/verified.
Loaded 500 row(s) from CSV into sales table.
Here are the most popular tickets in the past month:
- The North American International Auto Show
- Carlisle Ford Nationals
- Washington Spirits vs Sky Blue FC
```

## Capture Command Line Execution Log

Use `tee` to save a run log for submission:

```bash
python3 pipeline.py --create-table --csv-file data/third_party_sales.csv | tee run_log.txt
```

## Verification Queries (Optional)

Use MySQL client to verify loaded data:

```sql
SELECT COUNT(*) AS total_rows FROM sales;

SELECT event_name, SUM(num_tickets) AS tickets_sold
FROM sales
GROUP BY event_name
ORDER BY tickets_sold DESC
LIMIT 10;
```

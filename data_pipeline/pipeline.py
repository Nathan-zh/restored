import argparse
import csv
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

import mysql.connector


INSERT_SQL = """
INSERT INTO sales (
    ticket_id,
    trans_date,
    event_id,
    event_name,
    event_date,
    event_type,
    event_city,
    customer_id,
    price,
    num_tickets
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


POPULAR_TICKETS_SQL = """
SELECT
    event_name,
    SUM(num_tickets) AS total_tickets_sold
FROM sales
WHERE STR_TO_DATE(CAST(trans_date AS CHAR), '%Y%m%d') >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH)
GROUP BY event_name
ORDER BY total_tickets_sold DESC, event_name ASC
LIMIT %s
"""


def get_db_connection(host: str, port: int, user: str, password: str, database: str):
    connection = None
    try:
        connection = mysql.connector.connect(
            user=user,
            password=password,
            host=host,
            port=port,
            database=database,
        )
    except Exception as error:
        print("Error while connecting to database:", error)
    return connection


def create_sales_table(connection, ddl_path: Path) -> None:
    ddl_sql = ddl_path.read_text(encoding="utf-8")
    cursor = connection.cursor()
    try:
        cursor.execute(ddl_sql)
        connection.commit()
    finally:
        cursor.close()


def _to_int(value: str, field_name: str) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid integer for {field_name}: {value}") from exc


def _to_decimal(value: str, field_name: str) -> Decimal:
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal for {field_name}: {value}") from exc


def _build_row(record: dict) -> tuple:
    return (
        _to_int(record["ticket_id"], "ticket_id"),
        _to_int(record["trans_date"], "trans_date"),
        _to_int(record["event_id"], "event_id"),
        record["event_name"].strip(),
        record["event_date"].strip(),
        record["event_type"].strip(),
        record["event_city"].strip(),
        _to_int(record["customer_id"], "customer_id"),
        _to_decimal(record["price"], "price"),
        _to_int(record["num_tickets"], "num_tickets"),
    )


def load_third_party(connection, file_path_csv: Path) -> int:
    cursor = connection.cursor()
    rows_inserted = 0
    try:
        with file_path_csv.open("r", newline="", encoding="utf-8-sig") as file_obj:
            reader = csv.DictReader(file_obj)
            required_columns = {
                "ticket_id",
                "trans_date",
                "event_id",
                "event_name",
                "event_date",
                "event_type",
                "event_city",
                "customer_id",
                "price",
                "num_tickets",
            }

            if reader.fieldnames is None:
                raise ValueError("CSV file is missing headers")

            missing = required_columns - set(reader.fieldnames)
            if missing:
                raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

            for line_number, record in enumerate(reader, start=2):
                try:
                    row = _build_row(record)
                    cursor.execute(INSERT_SQL, row)
                    rows_inserted += 1
                except Exception as error:
                    raise ValueError(
                        f"Failed to parse/insert row at CSV line {line_number}: {error}"
                    ) from error

        connection.commit()
        return rows_inserted
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()


def query_popular_tickets(connection, limit: int = 3):
    cursor = connection.cursor()
    try:
        cursor.execute(POPULAR_TICKETS_SQL, (limit,))
        records = cursor.fetchall()
    finally:
        cursor.close()
    return records


def display_popular_tickets(records) -> None:
    print("Here are the most popular tickets in the past month:")
    if not records:
        print("- No records found for the past month.")
        return

    for event_name, _total_tickets in records:
        print(f"- {event_name}")


def parse_args():
    parser = argparse.ArgumentParser(description="Ticket sales data pipeline")
    parser.add_argument("--csv-file", required=True, help="Path to third-party CSV file")
    parser.add_argument(
        "--ddl-file",
        default="schema.sql",
        help="Path to SQL DDL file used to create sales table",
    )
    parser.add_argument(
        "--create-table",
        action="store_true",
        help="Create the sales table before loading data",
    )
    parser.add_argument("--top-n", type=int, default=3, help="Number of top events to display")

    parser.add_argument("--db-host", default=os.getenv("DB_HOST", "localhost"))
    parser.add_argument("--db-port", type=int, default=int(os.getenv("DB_PORT", "3306")))
    parser.add_argument("--db-user", default=os.getenv("DB_USER", ""))
    parser.add_argument("--db-password", default=os.getenv("DB_PASSWORD", ""))
    parser.add_argument("--db-name", default=os.getenv("DB_NAME", ""))

    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not args.db_user or not args.db_name:
        print("DB_USER and DB_NAME (or --db-user and --db-name) are required.")
        return 1

    connection = get_db_connection(
        host=args.db_host,
        port=args.db_port,
        user=args.db_user,
        password=args.db_password,
        database=args.db_name,
    )

    if connection is None:
        return 1

    try:
        if args.create_table:
            create_sales_table(connection, Path(args.ddl_file))
            print("Sales table created/verified.")

        rows_inserted = load_third_party(connection, Path(args.csv_file))
        print(f"Loaded {rows_inserted} row(s) from CSV into sales table.")

        records = query_popular_tickets(connection, limit=args.top_n)
        display_popular_tickets(records)
        return 0
    except Exception as error:
        print(f"Pipeline execution failed: {error}")
        return 1
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())

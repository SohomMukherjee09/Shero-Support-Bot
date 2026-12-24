"""Validate every knowledge-base CSV and load orders into SQLite.

Run from the repository root with: python App-Backend/scripts/load_csv.py
"""

import csv
import sys
from contextlib import closing
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR / "src"))

from shero_backend.config.database import DATABASE_PATH, get_connection, init_db  # noqa: E402


CSV_DIR = BACKEND_DIR / "data" / "knowledge_base"
ORDER_COLUMNS = (
    "order_id", "order_date", "product_sku", "product_name", "quantity",
    "unit_price", "order_total", "currency", "order_status", "dispatched_date",
    "estimated_delivery_date", "delivered_date",
)
REQUIRED = {
    "orders.csv": set(ORDER_COLUMNS[:9]),
    "faq.csv": {"faq_id", "category", "question", "answer"},
    "conversations.csv": {
        "conversation_id", "turn_number", "user_message", "expected_intent",
        "expected_outcome", "expected_bot_response",
    },
}


def load_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        if len(columns) != len(set(columns)) or not required <= set(columns):
            raise ValueError(f"{path.name}: missing or duplicate required columns")
        rows = []
        for line, row in enumerate(reader, start=2):
            if None in row or any(not (row[column] or "").strip() for column in required):
                raise ValueError(f"{path.name}:{line}: missing required value or extra column")
            rows.append(row)
    return rows


def unique(rows: list[dict[str, str]], columns: tuple[str, ...], name: str) -> None:
    seen = set()
    for line, row in enumerate(rows, start=2):
        key = tuple(row[column] for column in columns)
        if key in seen:
            raise ValueError(f"{name}:{line}: duplicate {', '.join(columns)}")
        seen.add(key)


def validate_csvs(csv_dir: Path = CSV_DIR) -> dict[str, list[dict[str, str]]]:
    paths = list(csv_dir.rglob("*.csv"))
    if {path.name for path in paths} != set(REQUIRED) or len(paths) != len(REQUIRED):
        raise ValueError("Expected exactly orders.csv, faq.csv, and conversations.csv")
    data = {path.name: load_csv(path, REQUIRED[path.name]) for path in paths}
    orders, faqs, conversations = (
        data["orders.csv"], data["faq.csv"], data["conversations.csv"]
    )
    if not orders or set(orders[0]) != set(ORDER_COLUMNS):
        raise ValueError("orders.csv: columns do not match the orders table")
    unique(orders, ("order_id",), "orders.csv")
    unique(faqs, ("faq_id",), "faq.csv")
    unique(conversations, ("conversation_id", "turn_number"), "conversations.csv")

    for line, row in enumerate(orders, start=2):
        for column in ("order_date", "dispatched_date", "estimated_delivery_date", "delivered_date"):
            if row[column]:
                try:
                    date.fromisoformat(row[column])
                except ValueError as exc:
                    raise ValueError(f"orders.csv:{line}: invalid {column}") from exc
        try:
            quantity = int(row["quantity"])
            price = Decimal(row["unit_price"])
            total = Decimal(row["order_total"])
        except (ValueError, InvalidOperation) as exc:
            raise ValueError(f"orders.csv:{line}: invalid quantity or price") from exc
        if quantity <= 0 or price < 0 or total != quantity * price:
            raise ValueError(f"orders.csv:{line}: invalid quantity or order total")

    order_ids = {row["order_id"] for row in orders}
    faq_ids = {row["faq_id"] for row in faqs}
    for line, row in enumerate(conversations, start=2):
        if row.get("order_id") and row["order_id"] not in order_ids:
            raise ValueError(f"conversations.csv:{line}: unknown order_id")
        if row.get("faq_id") and row["faq_id"] not in faq_ids:
            raise ValueError(f"conversations.csv:{line}: unknown faq_id")
        try:
            if int(row["turn_number"]) <= 0:
                raise ValueError
        except ValueError as exc:
            raise ValueError(f"conversations.csv:{line}: invalid turn_number") from exc
    return data


def import_orders(csv_dir: Path = CSV_DIR, db_path: Path = DATABASE_PATH) -> int:
    orders = validate_csvs(csv_dir)["orders.csv"]
    init_db(db_path)
    placeholders = ", ".join("?" for _ in ORDER_COLUMNS)
    columns = ", ".join(ORDER_COLUMNS)
    with closing(get_connection(db_path)) as connection:
        with connection:
            connection.execute("DELETE FROM orders")
            connection.executemany(
                f"INSERT INTO orders ({columns}) VALUES ({placeholders})",
                [tuple(row[column] or None for column in ORDER_COLUMNS) for row in orders],
            )
    return len(orders)


if __name__ == "__main__":
    count = import_orders()
    print(f"Validated all CSV files and imported {count} orders into {DATABASE_PATH}")

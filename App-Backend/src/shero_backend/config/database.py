"""SQLite connection and schema for order data."""

from contextlib import closing
from pathlib import Path
import sqlite3


DATABASE_PATH = Path(__file__).resolve().parents[3] / "data" / "orders.db"


def get_connection(db_path: Path = DATABASE_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path: Path = DATABASE_PATH) -> None:
    with closing(get_connection(db_path)) as connection:
        with connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    order_date TEXT NOT NULL,
                    product_sku TEXT NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price TEXT NOT NULL,
                    order_total TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    order_status TEXT NOT NULL,
                    dispatched_date TEXT,
                    estimated_delivery_date TEXT,
                    delivered_date TEXT
                )"""
            )

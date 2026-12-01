import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class _SQLiteCursorWrapper:
    """Adapter around sqlite3.Cursor supporting %s placeholders like MySQL."""

    def __init__(self, cursor):
        self._cursor = cursor

    @staticmethod
    def _adapt_query(query):
        return query.replace("%s", "?")

    def execute(self, query, params=None):
        adapted = self._adapt_query(query)
        if params is None:
            return self._cursor.execute(adapted)
        return self._cursor.execute(adapted, params)

    def executemany(self, query, seq_of_params):
        adapted = self._adapt_query(query)
        return self._cursor.executemany(adapted, seq_of_params)

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    def close(self):
        self._cursor.close()

    @property
    def lastrowid(self):
        return self._cursor.lastrowid

    @property
    def rowcount(self):
        return self._cursor.rowcount

    def __iter__(self):
        return iter(self._cursor)


class _SQLiteConnectionWrapper:
    """Adapter around sqlite3.Connection providing MySQL-compatible cursor behavior."""

    def __init__(self, conn):
        self._conn = conn
        self.db_engine = "sqlite"

    def cursor(self):
        return _SQLiteCursorWrapper(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def _create_sqlite_connection(db_path=None):
    resolved_path = Path(
        db_path
        or os.getenv("SQLITE_DB_PATH")
        or (Path(__file__).resolve().parent / "grocery_store.db")
    )
    if not resolved_path.is_absolute():
        resolved_path = BASE_DIR / resolved_path
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(resolved_path), check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON")
    return _SQLiteConnectionWrapper(conn)


def _create_mysql_connection():
    import mysql.connector

    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root"),
        database=os.getenv("MYSQL_DATABASE", "grocery_store"),
    )
    return conn


def get_sql_connection(db_path=None):
    """Create a database connection (SQLite by default, or MySQL via DB_ENGINE=mysql)."""
    engine = os.getenv("DB_ENGINE", "sqlite").strip().lower()
    if db_path is not None or engine != "mysql":
        return _create_sqlite_connection(db_path=db_path)
    return _create_mysql_connection()


def init_db(connection):
    """Initialize schema and seed initial data if tables are empty."""
    engine = getattr(connection, "db_engine", "mysql")
    cursor = connection.cursor()

    if engine == "sqlite":
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS uom (
                uom_id INTEGER PRIMARY KEY AUTOINCREMENT,
                uom_name TEXT NOT NULL UNIQUE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                uom_id INTEGER NOT NULL,
                price_per_unit REAL NOT NULL,
                FOREIGN KEY (uom_id) REFERENCES uom (uom_id) ON DELETE RESTRICT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                total REAL NOT NULL,
                datetime TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS order_details (
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity REAL NOT NULL,
                total_price REAL NOT NULL,
                PRIMARY KEY (order_id, product_id),
                FOREIGN KEY (order_id) REFERENCES orders (order_id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products (product_id) ON DELETE RESTRICT
            )
            """
        )
    else:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS uom (
                uom_id INT NOT NULL AUTO_INCREMENT,
                uom_name VARCHAR(45) NOT NULL UNIQUE,
                PRIMARY KEY (uom_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                product_id INT NOT NULL AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                uom_id INT NOT NULL,
                price_per_unit DOUBLE NOT NULL,
                PRIMARY KEY (product_id),
                CONSTRAINT fk_products_uom FOREIGN KEY (uom_id) REFERENCES uom (uom_id)
                    ON UPDATE NO ACTION ON DELETE RESTRICT
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id INT NOT NULL AUTO_INCREMENT,
                customer_name VARCHAR(100) NOT NULL,
                total DOUBLE NOT NULL,
                datetime DATETIME NOT NULL,
                PRIMARY KEY (order_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS order_details (
                order_id INT NOT NULL,
                product_id INT NOT NULL,
                quantity DOUBLE NOT NULL,
                total_price DOUBLE NOT NULL,
                PRIMARY KEY (order_id, product_id),
                CONSTRAINT fk_order_details_order FOREIGN KEY (order_id) REFERENCES orders (order_id)
                    ON UPDATE NO ACTION ON DELETE CASCADE,
                CONSTRAINT fk_order_details_product FOREIGN KEY (product_id) REFERENCES products (product_id)
                    ON UPDATE NO ACTION ON DELETE RESTRICT
            )
            """
        )

    cursor.execute("SELECT COUNT(*) FROM uom")
    uom_count = cursor.fetchone()[0]
    if uom_count == 0:
        default_uoms = [("each",), ("kg",), ("litre",), ("dozen",), ("pack",)]
        cursor.executemany("INSERT INTO uom (uom_name) VALUES (%s)", default_uoms)

    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]
    if product_count == 0:
        cursor.execute("SELECT uom_id, uom_name FROM uom")
        uom_map = {name: uid for uid, name in cursor.fetchall()}
        seed_products = [
            ("Rice", uom_map.get("kg", 1), 65.0),
            ("Milk", uom_map.get("litre", 1), 54.0),
            ("Eggs", uom_map.get("dozen", 1), 72.0),
            ("Bread", uom_map.get("pack", 1), 40.0),
            ("Tomatoes", uom_map.get("kg", 1), 30.0),
            ("Toothpaste", uom_map.get("each", 1), 95.0),
        ]
        cursor.executemany(
            "INSERT INTO products (name, uom_id, price_per_unit) VALUES (%s, %s, %s)",
            seed_products,
        )

    connection.commit()
    cursor.close()

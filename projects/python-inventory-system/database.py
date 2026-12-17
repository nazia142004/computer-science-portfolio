"""SQLite persistence layer for the Educational Inventory Management System.

Provides a clean connection manager, schema initialisation, parameterised CRUD
queries, search/filtering, stock adjustments, and summary aggregations.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "inventory.db"


class DatabaseError(Exception):
    """Raised when a low-level SQLite persistence operation fails."""


class DuplicateProductError(ValueError):
    """Raised when attempting to insert or rename to an existing product code."""


class ProductNotFoundError(LookupError):
    """Raised when a requested product identifier does not exist."""


@dataclass(frozen=True)
class ProductRecord:
    """Immutable representation of a persisted inventory item."""

    id: int
    product_code: str
    name: str
    category: str
    quantity: int
    unit_price: float
    reorder_level: int
    supplier: str
    is_synthetic: bool
    created_at: str
    updated_at: str

    @property
    def total_value(self) -> float:
        """Return total valuation (quantity * unit_price) rounded to 2 decimals."""
        return round(self.quantity * self.unit_price, 2)

    @property
    def is_low_stock(self) -> bool:
        """Return True when quantity is at or below the reorder threshold."""
        return self.quantity <= self.reorder_level


class InventoryDatabase:
    """Manages SQLite connections and parameterised inventory operations."""

    SCHEMA_SQL = """
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_code TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity >= 0),
        unit_price REAL NOT NULL CHECK (unit_price >= 0.0),
        reorder_level INTEGER NOT NULL DEFAULT 5 CHECK (reorder_level >= 0),
        supplier TEXT NOT NULL DEFAULT 'Unassigned',
        is_synthetic INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
    CREATE INDEX IF NOT EXISTS idx_products_code ON products(product_code);
    CREATE INDEX IF NOT EXISTS idx_products_quantity ON products(quantity);
    """

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize_schema()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a SQLite connection with row factory and foreign keys enabled."""
        conn: Optional[sqlite3.Connection] = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except sqlite3.Error as exc:
            if conn is not None:
                conn.rollback()
            raise DatabaseError(f"SQLite operation failed: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()

    def initialize_schema(self) -> None:
        """Create required tables and indexes if they do not yet exist."""
        try:
            with self.connect() as conn:
                conn.executescript(self.SCHEMA_SQL)
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to initialise schema: {exc}") from exc

    @staticmethod
    def _utc_now() -> str:
        """Return an ISO-8601 UTC timestamp string."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> ProductRecord:
        return ProductRecord(
            id=int(row["id"]),
            product_code=str(row["product_code"]),
            name=str(row["name"]),
            category=str(row["category"]),
            quantity=int(row["quantity"]),
            unit_price=float(row["unit_price"]),
            reorder_level=int(row["reorder_level"]),
            supplier=str(row["supplier"]),
            is_synthetic=bool(row["is_synthetic"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    def create_product(
        self,
        product_code: str,
        name: str,
        category: str,
        quantity: int,
        unit_price: float,
        reorder_level: int = 5,
        supplier: str = "Unassigned",
        is_synthetic: bool = False,
    ) -> ProductRecord:
        """Insert a new product and return the persisted ProductRecord."""
        now = self._utc_now()
        try:
            with self.connect() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO products (
                        product_code, name, category, quantity, unit_price,
                        reorder_level, supplier, is_synthetic, created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        product_code,
                        name,
                        category,
                        quantity,
                        unit_price,
                        reorder_level,
                        supplier,
                        1 if is_synthetic else 0,
                        now,
                        now,
                    ),
                )
                row = conn.execute(
                    "SELECT * FROM products WHERE id = ?",
                    (cursor.lastrowid,),
                ).fetchone()
                if row is None:
                    raise DatabaseError("Inserted product could not be retrieved.")
                return self._row_to_record(row)
        except DatabaseError as exc:
            if "UNIQUE constraint failed" in str(exc):
                raise DuplicateProductError(
                    f"Product code '{product_code}' already exists."
                ) from exc
            raise

    def get_by_code(self, product_code: str) -> Optional[ProductRecord]:
        """Return a product by its unique code, or None if not found."""
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM products WHERE UPPER(product_code) = UPPER(?)",
                (product_code.strip(),),
            ).fetchone()
            return self._row_to_record(row) if row is not None else None

    def list_products(
        self,
        category: Optional[str] = None,
        search_term: Optional[str] = None,
        low_stock_only: bool = False,
    ) -> list[ProductRecord]:
        """Return inventory products filtered by category, keyword, or low-stock status."""
        clauses: list[str] = []
        params: list[object] = []

        if category and category.strip():
            clauses.append("LOWER(category) = LOWER(?)")
            params.append(category.strip())

        if search_term and search_term.strip():
            like_pattern = f"%{search_term.strip()}%"
            clauses.append(
                "(product_code LIKE ? OR name LIKE ? OR category LIKE ? OR supplier LIKE ?)"
            )
            params.extend([like_pattern, like_pattern, like_pattern, like_pattern])

        if low_stock_only:
            clauses.append("quantity <= reorder_level")

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM products {where_sql} ORDER BY category ASC, name ASC"

        with self.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [self._row_to_record(row) for row in rows]

    def list_categories(self) -> list[str]:
        """Return distinct sorted category names currently in inventory."""
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT category FROM products ORDER BY category ASC"
            ).fetchall()
            return [str(row["category"]) for row in rows]

    def update_product(
        self,
        product_code: str,
        *,
        name: Optional[str] = None,
        category: Optional[str] = None,
        quantity: Optional[int] = None,
        unit_price: Optional[float] = None,
        reorder_level: Optional[int] = None,
        supplier: Optional[str] = None,
    ) -> ProductRecord:
        """Update mutable fields of an existing product identified by product_code."""
        existing = self.get_by_code(product_code)
        if existing is None:
            raise ProductNotFoundError(f"Product '{product_code}' was not found.")

        updated_name = name if name is not None else existing.name
        updated_category = category if category is not None else existing.category
        updated_qty = quantity if quantity is not None else existing.quantity
        updated_price = unit_price if unit_price is not None else existing.unit_price
        updated_reorder = (
            reorder_level if reorder_level is not None else existing.reorder_level
        )
        updated_supplier = supplier if supplier is not None else existing.supplier
        now = self._utc_now()

        with self.connect() as conn:
            conn.execute(
                """
                UPDATE products
                SET name = ?, category = ?, quantity = ?, unit_price = ?,
                    reorder_level = ?, supplier = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    updated_name,
                    updated_category,
                    updated_qty,
                    updated_price,
                    updated_reorder,
                    updated_supplier,
                    now,
                    existing.id,
                ),
            )
            row = conn.execute(
                "SELECT * FROM products WHERE id = ?",
                (existing.id,),
            ).fetchone()
            if row is None:
                raise DatabaseError("Updated product could not be retrieved.")
            return self._row_to_record(row)

    def delete_product(self, product_code: str) -> ProductRecord:
        """Delete a product by product_code and return the deleted record."""
        existing = self.get_by_code(product_code)
        if existing is None:
            raise ProductNotFoundError(f"Product '{product_code}' was not found.")

        with self.connect() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (existing.id,))
        return existing

    def get_summary_metrics(self) -> dict[str, object]:
        """Compute aggregate SKU count, total units, total valuation, and low-stock count."""
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS sku_count,
                    COALESCE(SUM(quantity), 0) AS total_units,
                    COALESCE(SUM(quantity * unit_price), 0.0) AS total_value,
                    COALESCE(SUM(CASE WHEN quantity <= reorder_level THEN 1 ELSE 0 END), 0) AS low_stock_count
                FROM products
                """
            ).fetchone()
            return {
                "sku_count": int(row["sku_count"]),
                "total_units": int(row["total_units"]),
                "total_value": round(float(row["total_value"]), 2),
                "low_stock_count": int(row["low_stock_count"]),
            }

"""Business logic and input validation for the Inventory Management System."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Optional

from database import (
    DuplicateProductError,
    InventoryDatabase,
    ProductNotFoundError,
    ProductRecord,
)


PRODUCT_CODE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,23}$")


class ValidationError(ValueError):
    """Raised when user-supplied product or stock values fail validation."""


def normalize_product_code(code: str) -> str:
    """Validate and normalise a product SKU/code (2-24 alphanumeric, '-', '_')."""
    if not isinstance(code, str):
        raise ValidationError("Product code must be a text string.")
    cleaned = code.strip().upper()
    if not PRODUCT_CODE_PATTERN.match(cleaned):
        raise ValidationError(
            "Product code must be 2-24 characters using letters, digits, '-' or '_'."
        )
    return cleaned


def validate_non_empty_text(value: str, field_name: str, max_length: int = 120) -> str:
    """Validate required text fields such as product name, category, or supplier."""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a text string.")
    cleaned = " ".join(value.strip().split())
    if not cleaned:
        raise ValidationError(f"{field_name} cannot be empty.")
    if len(cleaned) > max_length:
        raise ValidationError(
            f"{field_name} cannot exceed {max_length} characters."
        )
    return cleaned


def validate_non_negative_int(value: object, field_name: str) -> int:
    """Parse and validate non-negative integers (Rejects booleans and negatives)."""
    if isinstance(value, bool):
        raise ValidationError(f"{field_name} must be a whole number, not boolean.")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid whole number.") from exc
    if parsed < 0:
        raise ValidationError(f"{field_name} cannot be negative.")
    return parsed


def validate_non_negative_price(value: object, field_name: str = "Unit price") -> float:
    """Parse and validate non-negative currency values rounded to 2 decimal places."""
    if isinstance(value, bool):
        raise ValidationError(f"{field_name} must be a numeric amount.")
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc
    if parsed < 0:
        raise ValidationError(f"{field_name} cannot be negative.")
    return round(parsed, 2)


class InventoryService:
    """Coordinates validation, stock operations, valuation, and CSV exports."""

    def __init__(self, db: InventoryDatabase) -> None:
        self.db = db

    def add_item(
        self,
        product_code: str,
        name: str,
        category: str,
        quantity: object,
        unit_price: object,
        reorder_level: object = 5,
        supplier: str = "Unassigned",
        is_synthetic: bool = False,
    ) -> ProductRecord:
        """Validate inputs and persist a new inventory item."""
        norm_code = normalize_product_code(product_code)
        clean_name = validate_non_empty_text(name, "Product name")
        clean_category = validate_non_empty_text(category, "Category", max_length=60)
        clean_qty = validate_non_negative_int(quantity, "Quantity")
        clean_price = validate_non_negative_price(unit_price, "Unit price")
        clean_reorder = validate_non_negative_int(reorder_level, "Reorder level")
        clean_supplier = validate_non_empty_text(supplier, "Supplier", max_length=80)

        if self.db.get_by_code(norm_code) is not None:
            raise DuplicateProductError(
                f"Product code '{norm_code}' already exists in inventory."
            )

        return self.db.create_product(
            product_code=norm_code,
            name=clean_name,
            category=clean_category,
            quantity=clean_qty,
            unit_price=clean_price,
            reorder_level=clean_reorder,
            supplier=clean_supplier,
            is_synthetic=is_synthetic,
        )

    def get_item(self, product_code: str) -> ProductRecord:
        """Retrieve a single item or raise ProductNotFoundError."""
        norm_code = normalize_product_code(product_code)
        record = self.db.get_by_code(norm_code)
        if record is None:
            raise ProductNotFoundError(f"No product found with code '{norm_code}'.")
        return record

    def list_items(
        self,
        category: Optional[str] = None,
        search_term: Optional[str] = None,
        low_stock_only: bool = False,
    ) -> list[ProductRecord]:
        """List products with optional category, keyword, or low-stock filters."""
        return self.db.list_products(
            category=category,
            search_term=search_term,
            low_stock_only=low_stock_only,
        )

    def list_categories(self) -> list[str]:
        """Return all categories currently stored in inventory."""
        return self.db.list_categories()

    def update_item(
        self,
        product_code: str,
        *,
        name: Optional[str] = None,
        category: Optional[str] = None,
        quantity: Optional[object] = None,
        unit_price: Optional[object] = None,
        reorder_level: Optional[object] = None,
        supplier: Optional[str] = None,
    ) -> ProductRecord:
        """Validate supplied changes and update an existing inventory item."""
        norm_code = normalize_product_code(product_code)

        clean_name = (
            validate_non_empty_text(name, "Product name") if name is not None else None
        )
        clean_category = (
            validate_non_empty_text(category, "Category", max_length=60)
            if category is not None
            else None
        )
        clean_qty = (
            validate_non_negative_int(quantity, "Quantity")
            if quantity is not None
            else None
        )
        clean_price = (
            validate_non_negative_price(unit_price, "Unit price")
            if unit_price is not None
            else None
        )
        clean_reorder = (
            validate_non_negative_int(reorder_level, "Reorder level")
            if reorder_level is not None
            else None
        )
        clean_supplier = (
            validate_non_empty_text(supplier, "Supplier", max_length=80)
            if supplier is not None
            else None
        )

        return self.db.update_product(
            norm_code,
            name=clean_name,
            category=clean_category,
            quantity=clean_qty,
            unit_price=clean_price,
            reorder_level=clean_reorder,
            supplier=clean_supplier,
        )

    def adjust_stock(self, product_code: str, delta: object) -> ProductRecord:
        """Adjust product stock by a positive (restock) or negative (issue) delta."""
        if isinstance(delta, bool):
            raise ValidationError("Stock adjustment must be an integer.")
        try:
            delta_int = int(delta)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Stock adjustment must be a valid integer.") from exc

        existing = self.get_item(product_code)
        new_quantity = existing.quantity + delta_int
        if new_quantity < 0:
            raise ValidationError(
                f"Cannot reduce '{existing.product_code}' below 0 "
                f"(current stock: {existing.quantity}, change: {delta_int})."
            )
        return self.db.update_product(existing.product_code, quantity=new_quantity)

    def delete_item(self, product_code: str) -> ProductRecord:
        """Delete an inventory record by product code."""
        norm_code = normalize_product_code(product_code)
        return self.db.delete_product(norm_code)

    def get_low_stock_items(self) -> list[ProductRecord]:
        """Return all items where quantity <= reorder_level."""
        return self.db.list_products(low_stock_only=True)

    def calculate_total_inventory_value(self) -> float:
        """Return the aggregate inventory valuation across all stored SKUs."""
        summary = self.db.get_summary_metrics()
        return float(summary["total_value"])

    def get_summary(self) -> dict[str, object]:
        """Return inventory KPI dictionary."""
        return self.db.get_summary_metrics()

    def export_to_csv(self, output_path: Path | str) -> Path:
        """Export all inventory records to a UTF-8 CSV file and return its Path."""
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        items = self.list_items()

        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                [
                    "product_code",
                    "name",
                    "category",
                    "quantity",
                    "unit_price",
                    "total_value",
                    "reorder_level",
                    "low_stock",
                    "supplier",
                    "is_synthetic",
                    "updated_at",
                ]
            )
            for item in items:
                writer.writerow(
                    [
                        item.product_code,
                        item.name,
                        item.category,
                        item.quantity,
                        f"{item.unit_price:.2f}",
                        f"{item.total_value:.2f}",
                        item.reorder_level,
                        "YES" if item.is_low_stock else "NO",
                        item.supplier,
                        "SYNTHETIC" if item.is_synthetic else "USER",
                        item.updated_at,
                    ]
                )
        return target

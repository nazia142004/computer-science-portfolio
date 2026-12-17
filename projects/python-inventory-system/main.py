"""Command-line interface for the Educational Python Inventory Management System.

Supports interactive menu-driven execution as well as a non-interactive
`--demo` mode for reproducible demonstration and evidence generation.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, Optional

from database import (
    DEFAULT_DB_PATH,
    DatabaseError,
    DuplicateProductError,
    InventoryDatabase,
    ProductNotFoundError,
    ProductRecord,
)
from inventory import InventoryService, ValidationError
from seed_data import load_synthetic_demo_data


DEFAULT_EXPORT_DIR = Path(__file__).resolve().parent / "exports"


def format_product_table(items: Iterable[ProductRecord]) -> str:
    """Format product records into an aligned ASCII table for terminal display."""
    records = list(items)
    if not records:
        return "No inventory records matched your criteria."

    headers = (
        f"{'Code':<12} | {'Name':<38} | {'Category':<16} | "
        f"{'Qty':>5} | {'Reorder':>7} | {'Price (EUR)':>11} | {'Total (EUR)':>11} | {'Status':<9}"
    )
    divider = "-" * len(headers)
    lines = [headers, divider]

    for item in records:
        status = "LOW STOCK" if item.is_low_stock else "OK"
        short_name = (item.name[:35] + "...") if len(item.name) > 38 else item.name
        short_cat = (
            (item.category[:13] + "...") if len(item.category) > 16 else item.category
        )
        lines.append(
            f"{item.product_code:<12} | {short_name:<38} | {short_cat:<16} | "
            f"{item.quantity:>5} | {item.reorder_level:>7} | "
            f"{item.unit_price:>11.2f} | {item.total_value:>11.2f} | {status:<9}"
        )
    return "\n".join(lines)


def print_summary(service: InventoryService) -> None:
    """Print aggregate SKU, unit, valuation, and low-stock counts."""
    summary = service.get_summary()
    print("\n--- Inventory Valuation & Stock Summary ---")
    print(f"Distinct SKUs     : {summary['sku_count']}")
    print(f"Total Units       : {summary['total_units']}")
    print(f"Total Value (EUR) : {summary['total_value']:,.2f}")
    print(f"Low-Stock Alerts  : {summary['low_stock_count']}")


def prompt_optional(prompt_text: str) -> Optional[str]:
    """Prompt user for an optional value; empty input returns None."""
    raw = input(prompt_text).strip()
    return raw if raw else None


def handle_add_item(service: InventoryService) -> None:
    print("\n[Add Inventory Item]")
    code = input("Product Code (e.g. LAB-009): ")
    name = input("Product Name: ")
    category = input("Category: ")
    quantity = input("Initial Quantity: ")
    unit_price = input("Unit Price (EUR): ")
    reorder = input("Reorder Level [default 5]: ").strip() or "5"
    supplier = input("Supplier [default Unassigned]: ").strip() or "Unassigned"

    created = service.add_item(
        product_code=code,
        name=name,
        category=category,
        quantity=quantity,
        unit_price=unit_price,
        reorder_level=reorder,
        supplier=supplier,
        is_synthetic=False,
    )
    print(f"Added item '{created.product_code}' ({created.name}).")


def handle_update_item(service: InventoryService) -> None:
    print("\n[Update Inventory Record]")
    code = input("Enter Product Code to update: ")
    existing = service.get_item(code)
    print(f"Editing '{existing.product_code}' — press Enter to keep existing value.")

    name = prompt_optional(f"Name [{existing.name}]: ")
    category = prompt_optional(f"Category [{existing.category}]: ")
    quantity = prompt_optional(f"Quantity [{existing.quantity}]: ")
    unit_price = prompt_optional(f"Unit Price [{existing.unit_price:.2f}]: ")
    reorder = prompt_optional(f"Reorder Level [{existing.reorder_level}]: ")
    supplier = prompt_optional(f"Supplier [{existing.supplier}]: ")

    updated = service.update_item(
        existing.product_code,
        name=name,
        category=category,
        quantity=quantity,
        unit_price=unit_price,
        reorder_level=reorder,
        supplier=supplier,
    )
    print(f"Updated '{updated.product_code}' successfully.")


def handle_adjust_stock(service: InventoryService) -> None:
    print("\n[Adjust Stock Quantity]")
    code = input("Product Code: ")
    delta = input("Quantity change (e.g. +10 to restock, -3 to issue): ")
    updated = service.adjust_stock(code, delta)
    alert = " [LOW STOCK ALERT]" if updated.is_low_stock else ""
    print(
        f"Stock updated for '{updated.product_code}': "
        f"new quantity = {updated.quantity}{alert}"
    )


def handle_delete_item(service: InventoryService) -> None:
    print("\n[Delete Inventory Record]")
    code = input("Product Code to delete: ")
    existing = service.get_item(code)
    confirm = input(
        f"Confirm deletion of '{existing.product_code}' ({existing.name}) [y/N]: "
    ).strip().lower()
    if confirm != "y":
        print("Deletion cancelled.")
        return
    service.delete_item(existing.product_code)
    print(f"Deleted '{existing.product_code}'.")


def run_demo_session(db_path: Path, export_dir: Path) -> None:
    """Execute a deterministic non-interactive walkthrough using synthetic data."""
    print("====================================================================")
    print(" Python Inventory Management System - Synthetic Demonstration Run")
    print(" Note: All items below are explicitly labelled synthetic demo data.")
    print("====================================================================")

    db = InventoryDatabase(db_path)
    service = InventoryService(db)
    inserted, skipped = load_synthetic_demo_data(service)
    print(f"\nLoaded synthetic dataset: {inserted} inserted, {skipped} already present.")

    print("\n1. Full Inventory Listing:")
    print(format_product_table(service.list_items()))

    print("\n2. Filter by Category ('Peripherals'):")
    print(format_product_table(service.list_items(category="Peripherals")))

    print("\n3. Keyword Search ('Lab'):")
    print(format_product_table(service.list_items(search_term="Lab")))

    print("\n4. Low-Stock Items (quantity <= reorder_level):")
    print(format_product_table(service.get_low_stock_items()))

    print_summary(service)

    export_file = export_dir / "inventory_demo_export.csv"
    saved_path = service.export_to_csv(export_file)
    print(f"\n5. CSV Export written to: {saved_path}")


def run_interactive_cli(db_path: Path, export_dir: Path) -> None:
    """Launch the interactive terminal menu loop."""
    db = InventoryDatabase(db_path)
    service = InventoryService(db)

    if service.get_summary()["sku_count"] == 0:
        inserted, _ = load_synthetic_demo_data(service)
        print(
            f"Initialised new database with {inserted} explicitly labelled "
            "synthetic demonstration items."
        )

    menu = """
================ Inventory Management System ================
1. View all inventory items
2. Add new inventory item
3. Update existing inventory record
4. Adjust stock quantity (+/-)
5. Delete inventory record
6. Search products by keyword
7. Filter products by category
8. View low-stock alerts
9. View total inventory value & summary
10. Export inventory to CSV
11. Reload missing synthetic demo records
0. Exit
=============================================================
"""

    while True:
        print(menu)
        choice = input("Select an option (0-11): ").strip()
        try:
            if choice == "1":
                print("\n" + format_product_table(service.list_items()))
            elif choice == "2":
                handle_add_item(service)
            elif choice == "3":
                handle_update_item(service)
            elif choice == "4":
                handle_adjust_stock(service)
            elif choice == "5":
                handle_delete_item(service)
            elif choice == "6":
                term = input("Enter search keyword: ")
                print("\n" + format_product_table(service.list_items(search_term=term)))
            elif choice == "7":
                cats = service.list_categories()
                print("Available categories:", ", ".join(cats) if cats else "None")
                cat = input("Enter category name: ")
                print("\n" + format_product_table(service.list_items(category=cat)))
            elif choice == "8":
                print("\n" + format_product_table(service.get_low_stock_items()))
            elif choice == "9":
                print_summary(service)
            elif choice == "10":
                filename = input("CSV filename [inventory_export.csv]: ").strip() or "inventory_export.csv"
                path = service.export_to_csv(export_dir / Path(filename).name)
                print(f"Exported records to {path}")
            elif choice == "11":
                ins, skip = load_synthetic_demo_data(service)
                print(f"Synthetic seed check complete: {ins} inserted, {skip} skipped.")
            elif choice == "0":
                print("Exiting Inventory Management System.")
                break
            else:
                print("Invalid selection. Please enter a number between 0 and 11.")
        except (ValidationError, DuplicateProductError, ProductNotFoundError) as exc:
            print(f"[Input/Record Error] {exc}")
        except DatabaseError as exc:
            print(f"[Database Error] {exc}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Educational Python & SQLite Inventory Management System"
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite database file (defaults to data/inventory.db).",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a non-interactive demonstration sequence and exit.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.demo:
        run_demo_session(args.db, DEFAULT_EXPORT_DIR)
    else:
        run_interactive_cli(args.db, DEFAULT_EXPORT_DIR)


if __name__ == "__main__":
    main()

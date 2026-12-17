# Python Inventory Management System

A modular command-line inventory management application written in Python 3 with persistent SQLite storage, explicit input validation, low-stock monitoring, inventory valuation, CSV export, and an isolated `unittest` suite.

## Learning Objectives & Problem Addressed

Small laboratories and student workspaces often track hardware or lab stock using error-prone spreadsheets that lack duplicate-key checks or quantity constraints. This project addresses that problem by enforcing schema-level SQLite `CHECK` and `UNIQUE` constraints alongside application-level validation in Python.

## Features

- Create, view, update, and delete inventory items (`CRUD`).
- Prevent duplicate product codes (case-insensitive normalisation + `UNIQUE` constraint).
- Reject negative quantities, negative prices, negative reorder thresholds, and blank text fields.
- Adjust stock levels incrementally (`+restock` / `-issue`) while preventing stock from dropping below `0`.
- Search products by keyword across product code, name, category, and supplier.
- Filter products by category or low-stock status (`quantity <= reorder_level`).
- Compute aggregate SKU count, total stock units, and total inventory valuation (EUR).
- Export inventory records to UTF-8 CSV files.
- Persist all records locally using SQLite (`data/inventory.db`).

## Module Structure

| File | Responsibility |
| --- | --- |
| `main.py` | Interactive CLI menu and non-interactive `--demo` walkthrough |
| `inventory.py` | Business rules, input validation, stock adjustment, and CSV export (`InventoryService`) |
| `database.py` | SQLite connection management, schema creation, and parameterised SQL (`InventoryDatabase`) |
| `seed_data.py` | Eight explicitly labelled synthetic demonstration items |
| `test_inventory.py` | Automated `unittest` suite running against temporary SQLite databases |

## Synthetic Demonstration Data Notice

All initial records in `seed_data.py` (`SYN-LAP-001` through `SYN-PER-008`) are **fictional synthetic demonstration records** created strictly for software testing and portfolio presentation. They do not represent any real store catalogue or empirical dataset.

## Running Locally (Windows PowerShell)

From the project directory (`projects/python-inventory-system`):

```powershell
# Run the interactive CLI menu
python main.py

# Run the non-interactive demonstration walkthrough
python main.py --demo
```

> **macOS / Linux note:** Substitute `python3` for `python` if required by your system configuration.

## Running Automated Tests

```powershell
python -m unittest test_inventory.py -v
```

Tests run against a temporary SQLite database created via `tempfile.TemporaryDirectory()`, ensuring normal application data in `data/inventory.db` is never modified or overwritten during testing.

"""Automated unittest suite for the Python Inventory Management System.

Uses isolated temporary SQLite databases so running tests never modifies
normal application data.
"""

from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from database import DuplicateProductError, InventoryDatabase, ProductNotFoundError
from inventory import InventoryService, ValidationError
from seed_data import load_synthetic_demo_data


class TestInventoryManagementSystem(unittest.TestCase):
    """Covers CRUD, validation, stock adjustments, valuation, CSV export, and persistence."""

    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._temp_dir.name) / "test_inventory.db"
        self.export_path = Path(self._temp_dir.name) / "test_export.csv"
        self.db = InventoryDatabase(self.db_path)
        self.service = InventoryService(self.db)

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def test_add_and_retrieve_product(self) -> None:
        created = self.service.add_item(
            product_code="lab-101",
            name="Oscilloscope Probe",
            category="Electronics",
            quantity=10,
            unit_price=24.5,
            reorder_level=3,
            supplier="Test Instruments",
        )
        self.assertEqual(created.product_code, "LAB-101")
        self.assertEqual(created.total_value, 245.0)
        self.assertFalse(created.is_low_stock)

        fetched = self.service.get_item("LAB-101")
        self.assertEqual(fetched.name, "Oscilloscope Probe")
        self.assertEqual(fetched.quantity, 10)

    def test_reject_duplicate_product_code(self) -> None:
        self.service.add_item("SKU-001", "Item A", "Cat A", 5, 10.0)
        with self.assertRaises(DuplicateProductError):
            self.service.add_item("sku-001", "Item B", "Cat A", 2, 15.0)

    def test_reject_negative_quantity_and_price(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.add_item("NEG-01", "Bad Qty", "Test", -1, 10.0)
        with self.assertRaises(ValidationError):
            self.service.add_item("NEG-02", "Bad Price", "Test", 1, -5.25)
        with self.assertRaises(ValidationError):
            self.service.add_item("NEG-03", "Bad Reorder", "Test", 1, 5.0, reorder_level=-2)

    def test_reject_empty_fields_and_invalid_code(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.add_item("A", "Too Short Code", "Test", 1, 5.0)
        with self.assertRaises(ValidationError):
            self.service.add_item("VALID-1", "   ", "Test", 1, 5.0)
        with self.assertRaises(ValidationError):
            self.service.add_item("VALID-2", "Valid Name", "", 1, 5.0)

    def test_update_and_stock_adjustments(self) -> None:
        self.service.add_item("STK-01", "Ethernet Cable", "Networking", 10, 4.5, reorder_level=4)
        updated = self.service.update_item("STK-01", unit_price=5.0, name="Cat6 Ethernet Cable")
        self.assertEqual(updated.unit_price, 5.0)
        self.assertEqual(updated.name, "Cat6 Ethernet Cable")

        issued = self.service.adjust_stock("STK-01", -7)
        self.assertEqual(issued.quantity, 3)
        self.assertTrue(issued.is_low_stock)

        restocked = self.service.adjust_stock("STK-01", 5)
        self.assertEqual(restocked.quantity, 8)
        self.assertFalse(restocked.is_low_stock)

        with self.assertRaises(ValidationError):
            self.service.adjust_stock("STK-01", -9)

    def test_delete_product(self) -> None:
        self.service.add_item("DEL-01", "Temporary Item", "Misc", 2, 3.0)
        deleted = self.service.delete_item("DEL-01")
        self.assertEqual(deleted.product_code, "DEL-01")

        with self.assertRaises(ProductNotFoundError):
            self.service.get_item("DEL-01")
        with self.assertRaises(ProductNotFoundError):
            self.service.delete_item("DEL-01")

    def test_search_filter_low_stock_and_valuation(self) -> None:
        inserted, skipped = load_synthetic_demo_data(self.service)
        self.assertEqual(inserted, 8)
        self.assertEqual(skipped, 0)

        peripherals = self.service.list_items(category="Peripherals")
        self.assertEqual(len(peripherals), 2)

        lab_matches = self.service.list_items(search_term="Lab")
        self.assertGreaterEqual(len(lab_matches), 2)

        low_stock = self.service.get_low_stock_items()
        low_codes = {item.product_code for item in low_stock}
        self.assertEqual(low_codes, {"SYN-MON-002", "SYN-NET-004", "SYN-ACC-006"})

        expected_total = round(
            12 * 749.00
            + 4 * 189.50
            + 18 * 64.90
            + 3 * 92.00
            + 9 * 79.99
            + 2 * 34.50
            + 14 * 45.00
            + 25 * 22.00,
            2,
        )
        self.assertAlmostEqual(
            self.service.calculate_total_inventory_value(),
            expected_total,
            places=2,
        )

    def test_csv_export(self) -> None:
        self.service.add_item("CSV-01", "SSD Enclosure", "Storage", 4, 19.95, reorder_level=2)
        output_file = self.service.export_to_csv(self.export_path)
        self.assertTrue(output_file.exists())

        with output_file.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["product_code"], "CSV-01")
        self.assertEqual(rows[0]["total_value"], "79.80")
        self.assertEqual(rows[0]["low_stock"], "NO")

    def test_database_persistence_across_instances(self) -> None:
        self.service.add_item("PER-01", "Logic Analyzer", "Electronics", 6, 120.0)
        # Re-open SQLite database from disk in a brand-new service instance.
        reopened_db = InventoryDatabase(self.db_path)
        reopened_service = InventoryService(reopened_db)
        persisted = reopened_service.get_item("PER-01")
        self.assertEqual(persisted.name, "Logic Analyzer")
        self.assertEqual(persisted.quantity, 6)
        self.assertEqual(persisted.unit_price, 120.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Synthetic demonstration dataset for the Educational Inventory Management System.

All records in SYNTHETIC_PRODUCTS are fictional, authored explicitly for
educational demonstration and software verification. They do not represent
any real commercial catalogue or empirical sales dataset.
"""

from __future__ import annotations

from typing import TypedDict

from database import DuplicateProductError
from inventory import InventoryService


class SyntheticProduct(TypedDict):
    product_code: str
    name: str
    category: str
    quantity: int
    unit_price: float
    reorder_level: int
    supplier: str


SYNTHETIC_PRODUCTS: list[SyntheticProduct] = [
    {
        "product_code": "SYN-LAP-001",
        "name": "Campus Pro 14 Notebook (Synthetic Demo)",
        "category": "Computing",
        "quantity": 12,
        "unit_price": 749.00,
        "reorder_level": 5,
        "supplier": "Demo Hardware Supply",
    },
    {
        "product_code": "SYN-MON-002",
        "name": "24-Inch IPS Lab Display (Synthetic Demo)",
        "category": "Displays",
        "quantity": 4,
        "unit_price": 189.50,
        "reorder_level": 5,
        "supplier": "Demo Visual Systems",
    },
    {
        "product_code": "SYN-PER-003",
        "name": "Mechanical Keyboard ISO-DE (Synthetic Demo)",
        "category": "Peripherals",
        "quantity": 18,
        "unit_price": 64.90,
        "reorder_level": 6,
        "supplier": "Demo Input Devices",
    },
    {
        "product_code": "SYN-NET-004",
        "name": "Managed 8-Port Gigabit Switch (Synthetic Demo)",
        "category": "Networking",
        "quantity": 3,
        "unit_price": 92.00,
        "reorder_level": 4,
        "supplier": "Demo NetWorks",
    },
    {
        "product_code": "SYN-STO-005",
        "name": "1TB NVMe M.2 SSD Module (Synthetic Demo)",
        "category": "Storage",
        "quantity": 9,
        "unit_price": 79.99,
        "reorder_level": 4,
        "supplier": "Demo Flash Corp",
    },
    {
        "product_code": "SYN-ACC-006",
        "name": "USB-C Multiport Lab Hub (Synthetic Demo)",
        "category": "Accessories",
        "quantity": 2,
        "unit_price": 34.50,
        "reorder_level": 5,
        "supplier": "Demo Input Devices",
    },
    {
        "product_code": "SYN-EMB-007",
        "name": "Microcontroller Starter Kit (Synthetic Demo)",
        "category": "Embedded Systems",
        "quantity": 14,
        "unit_price": 45.00,
        "reorder_level": 5,
        "supplier": "Demo Lab Kits",
    },
    {
        "product_code": "SYN-PER-008",
        "name": "Ergonomic Wired Optical Mouse (Synthetic Demo)",
        "category": "Peripherals",
        "quantity": 25,
        "unit_price": 22.00,
        "reorder_level": 8,
        "supplier": "Demo Input Devices",
    },
]


def load_synthetic_demo_data(service: InventoryService) -> tuple[int, int]:
    """Insert synthetic demonstration items, skipping codes that already exist.

    Returns a tuple of (inserted_count, skipped_count).
    """
    inserted = 0
    skipped = 0
    for item in SYNTHETIC_PRODUCTS:
        try:
            service.add_item(
                product_code=item["product_code"],
                name=item["name"],
                category=item["category"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                reorder_level=item["reorder_level"],
                supplier=item["supplier"],
                is_synthetic=True,
            )
            inserted += 1
        except DuplicateProductError:
            skipped += 1
    return inserted, skipped

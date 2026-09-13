"""Business logic for pricing and order creation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import uuid4

from .catalog import CATALOG, Product

TAX_RATE = Decimal("0.0825")


@dataclass(slots=True)
class LineItem:
    product_id: str
    quantity: int


def list_products() -> list[Product]:
    return list(CATALOG.values())


def calculate_tax_cents(subtotal_cents: int) -> int:
    subtotal = Decimal(subtotal_cents) / Decimal("100")
    tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return int(tax * 100)


def build_order(customer_email: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    normalized_email = customer_email.strip().lower()
    if not normalized_email or "@" not in normalized_email:
        raise ValueError("customer_email must be a valid email address")
    if not isinstance(items, list) or not items:
        raise ValueError("items must not be empty")

    normalized_items: list[dict[str, Any]] = []
    subtotal_cents = 0

    for raw_item in items:
        item = LineItem(
            product_id=str(raw_item["product_id"]),
            quantity=int(raw_item["quantity"]),
        )
        if item.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        product = CATALOG.get(item.product_id)
        if product is None:
            raise ValueError(f"unknown product_id: {item.product_id}")
        line_total = product["price_cents"] * item.quantity
        subtotal_cents += line_total
        normalized_items.append(
            {
                "product_id": product["id"],
                "name": product["name"],
                "quantity": item.quantity,
                "unit_price_cents": product["price_cents"],
                "line_total_cents": line_total,
            }
        )

    shipping_cents = 0 if subtotal_cents >= 7500 else 799
    tax_cents = calculate_tax_cents(subtotal_cents)
    total_cents = subtotal_cents + shipping_cents + tax_cents

    return {
        "order_id": f"ord_{uuid4().hex[:12]}",
        "customer_email": normalized_email,
        "status": "pending_payment",
        "created_at": datetime.now(UTC).isoformat(),
        "items": normalized_items,
        "summary": {
            "currency": "USD",
            "subtotal_cents": subtotal_cents,
            "shipping_cents": shipping_cents,
            "tax_cents": tax_cents,
            "total_cents": total_cents,
        },
    }

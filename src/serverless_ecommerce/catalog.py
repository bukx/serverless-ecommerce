"""Static catalog data used by the checkout flow."""

from __future__ import annotations

from typing import TypedDict


class Product(TypedDict):
    id: str
    name: str
    price_cents: int
    currency: str


CATALOG: dict[str, Product] = {
    "sku-hoodie": {
        "id": "sku-hoodie",
        "name": "Cloud Hoodie",
        "price_cents": 5500,
        "currency": "USD",
    },
    "sku-mug": {
        "id": "sku-mug",
        "name": "On-Call Mug",
        "price_cents": 1800,
        "currency": "USD",
    },
    "sku-sticker-pack": {
        "id": "sku-sticker-pack",
        "name": "Kubernetes Sticker Pack",
        "price_cents": 900,
        "currency": "USD",
    },
}

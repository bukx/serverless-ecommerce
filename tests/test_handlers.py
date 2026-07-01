from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from serverless_ecommerce.handlers import (  # noqa: E402
    create_order_handler,
    get_order_handler,
    list_products_handler,
)
from serverless_ecommerce.service import calculate_tax_cents  # noqa: E402


class HandlerTests(unittest.TestCase):
    def test_catalog_handler_returns_products(self) -> None:
        response = list_products_handler({}, None)
        self.assertEqual(response["statusCode"], 200)
        payload = json.loads(response["body"])
        self.assertGreaterEqual(len(payload["products"]), 3)

    def test_create_and_get_order(self) -> None:
        create_response = create_order_handler(
            {
                "body": {
                    "customer_email": "buyer@example.com",
                    "items": [
                        {"product_id": "sku-hoodie", "quantity": 1},
                        {"product_id": "sku-mug", "quantity": 2},
                    ],
                }
            },
            None,
        )
        self.assertEqual(create_response["statusCode"], 201)
        create_payload = json.loads(create_response["body"])
        order_id = create_payload["order"]["order_id"]

        lookup_response = get_order_handler(
            {"pathParameters": {"order_id": order_id}},
            None,
        )
        self.assertEqual(lookup_response["statusCode"], 200)
        lookup_payload = json.loads(lookup_response["body"])
        self.assertEqual(
            lookup_payload["order"]["customer_email"],
            "buyer@example.com",
        )

    def test_create_order_rejects_bad_input(self) -> None:
        response = create_order_handler(
            {
                "body": {
                    "customer_email": "not-an-email",
                    "items": [{"product_id": "sku-mug", "quantity": 0}],
                }
            },
            None,
        )
        self.assertEqual(response["statusCode"], 400)

    def test_tax_rounding_uses_currency_safe_rounding(self) -> None:
        self.assertEqual(calculate_tax_cents(200), 17)


if __name__ == "__main__":
    unittest.main()

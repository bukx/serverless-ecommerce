"""Lambda-style handlers for the e-commerce MVP."""

from __future__ import annotations

from typing import Any

from .repository import repository
from .service import build_order, list_products


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {"statusCode": status_code, "body": body}


def list_products_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del event, context
    return _response(200, {"products": list_products()})


def create_order_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del context
    body = event.get("body") or {}
    try:
        order = build_order(
            customer_email=body["customer_email"],
            items=body["items"],
        )
    except (KeyError, TypeError, ValueError) as exc:
        return _response(400, {"error": str(exc)})
    repository.save(order)
    return _response(201, {"order": order})


def get_order_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del context
    path_params = event.get("pathParameters") or {}
    order_id = path_params.get("order_id")
    if not order_id:
        return _response(400, {"error": "order_id path parameter is required"})
    order = repository.get(order_id)
    if order is None:
        return _response(404, {"error": "order not found"})
    return _response(200, {"order": order})

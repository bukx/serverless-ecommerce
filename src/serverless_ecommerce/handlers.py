"""Lambda-style handlers for the deployable e-commerce API."""

from __future__ import annotations

import json
from typing import Any

from .payments import charge_order
from .repository import get_repository
from .service import build_order, list_products


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _body(event: dict[str, Any]) -> dict[str, Any]:
    raw = event.get("body") or {}
    if isinstance(raw, str):
        return json.loads(raw) if raw else {}
    return raw


def _actor(event: dict[str, Any]) -> str | None:
    request_context = event.get("requestContext") or {}
    authorizer = request_context.get("authorizer") or {}
    identity = request_context.get("identity") or {}
    return (
        authorizer.get("principalId")
        or identity.get("userArn")
        or identity.get("user")
    )


def list_products_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del event, context
    return _response(200, {"products": list_products()})


def create_order_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del context
    try:
        body = _body(event)
        order = build_order(
            customer_email=body["customer_email"],
            items=body["items"],
        )
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return _response(400, {"error": "invalid order request"})

    actor = _actor(event)
    if actor:
        order["created_by"] = actor

    try:
        payment = charge_order(order)
        get_repository().save(order)
    except Exception as exc:
        print(f"checkout error: {exc}")
        return _response(502, {"error": "unable to process order at this time"})

    order["payment"] = payment
    order["status"] = "paid" if payment["status"] in {"succeeded", "paid"} else "payment_processing"
    return _response(201, {"order": order})


def get_order_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del context
    path_params = event.get("pathParameters") or {}
    order_id = path_params.get("order_id")
    if not order_id:
        return _response(400, {"error": "order_id path parameter is required"})
    try:
        order = get_repository().get(order_id)
    except Exception as exc:
        print(f"lookup error: {exc}")
        return _response(500, {"error": "unable to fetch order"})
    if order is None:
        return _response(404, {"error": "order not found"})
    actor = _actor(event)
    owner = order.get("created_by")
    if owner and actor and owner != actor:
        return _response(403, {"error": "forbidden"})
    return _response(200, {"order": order})


def health_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del event, context
    return _response(200, {"status": "ok"})

"""Lambda-style handlers for the deployable e-commerce API."""

from __future__ import annotations

import base64
import json
import logging
from typing import Any

from .payments import charge_order
from .repository import get_repository
from .service import build_order, list_products

logger = logging.getLogger(__name__)


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _body(event: dict[str, Any]) -> dict[str, Any]:
    raw = event.get("body")
    if raw in (None, ""):
        return {}
    if event.get("isBase64Encoded"):
        if not isinstance(raw, str):
            raise TypeError("body must be a base64-encoded string")
        raw = base64.b64decode(raw).decode("utf-8")
    if isinstance(raw, str):
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("body must decode to a JSON object")
        return parsed
    if isinstance(raw, dict):
        return raw
    raise TypeError("body must be a JSON object or JSON string")


def _actor(event: dict[str, Any]) -> str | None:
    request_context = event.get("requestContext") or {}
    authorizer = request_context.get("authorizer") or {}
    jwt = authorizer.get("jwt") or {}
    jwt_claims = jwt.get("claims") or {}
    claims = authorizer.get("claims") or {}
    identity = request_context.get("identity") or {}
    return (
        authorizer.get("principalId")
        or jwt_claims.get("sub")
        or jwt_claims.get("email")
        or claims.get("sub")
        or claims.get("email")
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

    repository = get_repository()
    try:
        repository.save(order)
        payment = charge_order(order)
    except Exception:
        logger.exception("checkout error")
        order["status"] = "payment_failed"
        try:
            repository.save(order)
        except Exception:
            logger.exception("failed to persist payment failure state")
        return _response(
            502,
            {
                "error": "unable to process order at this time",
                "order_id": order["order_id"],
            },
        )

    order["payment"] = payment
    order["status"] = "paid" if payment["status"] in {"succeeded", "paid"} else "payment_processing"

    try:
        stored_order = repository.save(order)
    except Exception as exc:
        logger.exception("checkout persistence error: %s", exc)
        return _response(
            500,
            {
                "error": "order charged but could not be finalized",
                "order_id": order["order_id"],
            },
        )

    return _response(201, {"order": stored_order})


def get_order_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    del context
    path_params = event.get("pathParameters") or {}
    order_id = path_params.get("order_id")
    if not order_id:
        return _response(400, {"error": "order_id path parameter is required"})
    try:
        order = get_repository().get(order_id)
    except Exception as exc:
        logger.exception("lookup error: %s", exc)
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

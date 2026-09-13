"""Optional payment integrations."""

from __future__ import annotations

import importlib
import json
import os
from urllib import parse, request


def charge_order(order: dict) -> dict:
    backend = os.getenv("PAYMENT_BACKEND", "mock").strip().lower()
    if backend in {"", "mock"}:
        return {
            "backend": "mock",
            "status": "paid",
            "payment_reference": f"mock_{order['order_id']}",
        }
    if backend != "stripe":
        raise ValueError(f"unsupported payment backend: {backend}")
    return _charge_with_stripe(order)


def _charge_with_stripe(order: dict) -> dict:
    secret_arn = os.getenv("STRIPE_SECRET_ARN", "").strip()
    if not secret_arn:
        raise ValueError("STRIPE_SECRET_ARN must be set for Stripe payments")

    boto3 = importlib.import_module("boto3")
    secret = boto3.client("secretsmanager").get_secret_value(SecretId=secret_arn)
    secret_text = secret.get("SecretString", "")
    try:
        parsed = json.loads(secret_text)
        api_key = parsed.get("api_key", secret_text)
    except json.JSONDecodeError:
        api_key = secret_text

    payload = parse.urlencode(
        {
            "amount": order["summary"]["total_cents"],
            "currency": order["summary"]["currency"].lower(),
            "confirm": "true",
            "payment_method_types[]": "card",
            "description": f"Order {order['order_id']}",
            "metadata[order_id]": order["order_id"],
        }
    ).encode()
    req = request.Request(
        "https://api.stripe.com/v1/payment_intents",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Idempotency-Key": order["order_id"],
        },
        method="POST",
    )
    with request.urlopen(req, timeout=15) as resp:
        body = json.loads(resp.read().decode())
    return {
        "backend": "stripe",
        "status": body["status"],
        "payment_reference": body["id"],
    }

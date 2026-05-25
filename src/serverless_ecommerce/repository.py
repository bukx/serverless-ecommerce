"""Storage adapter used by handlers.

The local default keeps the project runnable without DynamoDB.
"""

from __future__ import annotations

from copy import deepcopy


class OrderRepository:
    """Small in-memory repository for local runs and tests."""

    def __init__(self) -> None:
        self._orders: dict[str, dict] = {}

    def save(self, order: dict) -> dict:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(order)

    def get(self, order_id: str) -> dict | None:
        order = self._orders.get(order_id)
        return deepcopy(order) if order else None


repository = OrderRepository()

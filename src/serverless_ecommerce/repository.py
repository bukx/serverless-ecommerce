"""Storage adapters for local runs and AWS deployment."""

from __future__ import annotations

import importlib
import os
from copy import deepcopy
from typing import Protocol


class Repository(Protocol):
    def save(self, order: dict) -> dict: ...
    def get(self, order_id: str) -> dict | None: ...


class InMemoryOrderRepository:
    """Small in-memory repository for local runs and tests."""

    def __init__(self) -> None:
        self._orders: dict[str, dict] = {}

    def save(self, order: dict) -> dict:
        self._orders[order["order_id"]] = deepcopy(order)
        return deepcopy(order)

    def get(self, order_id: str) -> dict | None:
        order = self._orders.get(order_id)
        return deepcopy(order) if order else None


class DynamoDbOrderRepository:
    def __init__(self, table_name: str) -> None:
        self._table_name = table_name
        self._table = None

    @property
    def table(self):
        if self._table is None:
            boto3 = importlib.import_module("boto3")
            self._table = boto3.resource("dynamodb").Table(self._table_name)
        return self._table

    def save(self, order: dict) -> dict:
        self.table.put_item(Item=order)
        return deepcopy(order)

    def get(self, order_id: str) -> dict | None:
        response = self.table.get_item(Key={"order_id": order_id})
        order = response.get("Item")
        return deepcopy(order) if order else None


_local_repository = InMemoryOrderRepository()


def get_repository() -> Repository:
    table_name = os.getenv("ORDERS_TABLE_NAME", "").strip()
    if table_name:
        return DynamoDbOrderRepository(table_name)
    return _local_repository

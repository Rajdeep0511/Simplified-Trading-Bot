"""Order placement service."""

from __future__ import annotations

from typing import Any

from .client import BinanceFuturesClient
from .validators import validate_order_input


def build_order_payload(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str]:
    """Validate CLI input and build a Binance order payload."""
    payload = validate_order_input(symbol, side, order_type, quantity, price)
    if payload["type"] == "LIMIT":
        payload["timeInForce"] = "GTC"
    return payload


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> tuple[dict[str, str], dict[str, Any]]:
    """Build, submit, and return an order request and Binance response."""
    request_payload = build_order_payload(symbol, side, order_type, quantity, price)
    response = client.place_order(request_payload)
    return request_payload, response


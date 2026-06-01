"""Input validation helpers for order placement."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    value = symbol.strip().upper()
    if not value:
        raise ValidationError("symbol is required")
    if not value.endswith("USDT"):
        raise ValidationError("symbol must be a USDT-M futures pair such as BTCUSDT")
    if not value.replace("USDT", "").isalnum():
        raise ValidationError("symbol may contain only letters and numbers")
    return value


def normalize_side(side: str) -> str:
    value = side.strip().upper()
    if value not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return value


def normalize_order_type(order_type: str) -> str:
    value = order_type.strip().upper()
    if value not in VALID_ORDER_TYPES:
        raise ValidationError("type must be MARKET or LIMIT")
    return value


def positive_decimal(name: str, value: str | float | int | Decimal) -> Decimal:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{name} must be a valid number") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{name} must be greater than zero")
    return decimal_value


def decimal_to_plain_string(value: Decimal) -> str:
    """Return a Decimal without scientific notation or unnecessary trailing zeroes."""
    plain_value = format(value, "f")
    if "." in plain_value:
        plain_value = plain_value.rstrip("0").rstrip(".")
    return plain_value


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float | int | Decimal,
    price: str | float | int | Decimal | None = None,
) -> dict[str, str]:
    normalized_type = normalize_order_type(order_type)
    normalized_price = None

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        normalized_price = decimal_to_plain_string(positive_decimal("price", price))
    elif price is not None:
        raise ValidationError("price is only accepted for LIMIT orders")

    result = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": decimal_to_plain_string(positive_decimal("quantity", quantity)),
    }
    if normalized_price is not None:
        result["price"] = normalized_price
    return result

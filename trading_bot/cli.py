"""Command-line entry point for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any

from bot.client import BinanceFuturesClient, TESTNET_BASE_URL
from bot.exceptions import BinanceAPIError, BinanceNetworkError, TradingBotError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import build_order_payload, place_order


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument("--base-url", default=TESTNET_BASE_URL, help="Binance Futures Testnet base URL")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Path to log file")
    parser.add_argument("--verbose", action="store_true", help="Also print debug logs to the console")
    return parser.parse_args()


def print_summary(title: str, values: dict[str, Any]) -> None:
    print(f"\n{title}")
    print("-" * len(title))
    for key, value in values.items():
        print(f"{key}: {value}")


def extract_response_details(response: dict[str, Any]) -> dict[str, Any]:
    return {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
    }


def main() -> int:
    args = parse_args()
    logger = configure_logging(args.log_file, verbose=args.verbose)

    try:
        request_payload = build_order_payload(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        print_summary("Order Request Summary", request_payload)

        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
            base_url=args.base_url,
            logger=logger,
        )
        _, response = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        print_summary("Order Response Details", extract_response_details(response))
        print("\nSUCCESS: order submitted to Binance Futures Testnet.")
        return 0
    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        print(f"\nFAILURE: {exc}", file=sys.stderr)
        return 2
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\nFAILURE: invalid input - {exc}", file=sys.stderr)
        return 2
    except BinanceAPIError as exc:
        logger.error("API error: %s status_code=%s payload=%s", exc, exc.status_code, exc.payload)
        print(f"\nFAILURE: Binance API error - {exc}", file=sys.stderr)
        return 1
    except BinanceNetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"\nFAILURE: network error - {exc}", file=sys.stderr)
        return 1
    except TradingBotError as exc:
        logger.error("Trading bot error: %s", exc)
        print(f"\nFAILURE: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


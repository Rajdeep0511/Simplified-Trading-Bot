import unittest

from bot.exceptions import ValidationError
from bot.orders import build_order_payload


class BuildOrderPayloadTests(unittest.TestCase):
    def test_market_order_payload(self):
        payload = build_order_payload("btcusdt", "buy", "MARKET", "0.001")

        self.assertEqual(
            payload,
            {
                "symbol": "BTCUSDT",
                "side": "BUY",
                "type": "MARKET",
                "quantity": "0.001",
            },
        )

    def test_limit_order_payload(self):
        payload = build_order_payload("ETHUSDT", "SELL", "limit", "0.0100", "2500.00")

        self.assertEqual(payload["type"], "LIMIT")
        self.assertEqual(payload["quantity"], "0.01")
        self.assertEqual(payload["price"], "2500")
        self.assertEqual(payload["timeInForce"], "GTC")

    def test_limit_requires_price(self):
        with self.assertRaises(ValidationError):
            build_order_payload("BTCUSDT", "BUY", "LIMIT", "0.001")

    def test_market_rejects_price(self):
        with self.assertRaises(ValidationError):
            build_order_payload("BTCUSDT", "BUY", "MARKET", "0.001", "100")


if __name__ == "__main__":
    unittest.main()


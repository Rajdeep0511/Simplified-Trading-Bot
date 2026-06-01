"""Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

from .exceptions import BinanceAPIError, BinanceNetworkError


TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """Small REST wrapper for signed Binance USDT-M Futures Testnet requests."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = TESTNET_BASE_URL,
        timeout: int = 10,
        logger: logging.Logger | None = None,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET are required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": api_key})
        self.logger = logger or logging.getLogger("trading_bot.client")

    def place_order(self, params: dict[str, Any]) -> dict[str, Any]:
        """Place a signed order through /fapi/v1/order."""
        return self._signed_request("POST", "/fapi/v1/order", params)

    def _signed_request(self, method: str, path: str, params: dict[str, Any]) -> dict[str, Any]:
        request_params = dict(params)
        request_params["timestamp"] = int(time.time() * 1000)
        request_params.setdefault("recvWindow", 5000)

        query_string = urlencode(request_params, doseq=True)
        signature = hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()
        signed_params = f"{query_string}&signature={signature}"
        url = f"{self.base_url}{path}"

        safe_params = {key: value for key, value in request_params.items() if key != "signature"}
        self.logger.info("API request method=%s path=%s params=%s", method, path, safe_params)

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=signed_params if method.upper() == "GET" else None,
                data=signed_params if method.upper() != "GET" else None,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network failure during Binance request")
            raise BinanceNetworkError(f"Network error while calling Binance: {exc}") from exc

        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        self.logger.info("API response status_code=%s payload=%s", response.status_code, payload)

        if response.status_code >= 400:
            message = payload.get("msg", "Binance API error") if isinstance(payload, dict) else str(payload)
            self.logger.error("Binance API error status_code=%s payload=%s", response.status_code, payload)
            raise BinanceAPIError(message, status_code=response.status_code, payload=payload)

        if not isinstance(payload, dict):
            raise BinanceAPIError("Unexpected non-JSON response from Binance", response.status_code, payload)

        return payload


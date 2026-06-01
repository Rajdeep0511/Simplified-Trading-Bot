"""Custom exceptions for the trading bot."""


class TradingBotError(Exception):
    """Base exception for application-level errors."""


class ValidationError(TradingBotError):
    """Raised when CLI or order input is invalid."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an error response."""

    def __init__(self, message: str, status_code: int | None = None, payload: object | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class BinanceNetworkError(TradingBotError):
    """Raised when Binance cannot be reached."""


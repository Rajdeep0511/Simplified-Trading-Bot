# Simplified Trading Bot

A small Python 3 CLI application for placing MARKET and LIMIT orders on Binance Futures Testnet (USDT-M).

The app uses direct REST calls against:

```text
https://testnet.binancefuture.com
```

## Features

- Places MARKET and LIMIT orders.
- Supports BUY and SELL sides.
- Validates CLI input before calling Binance.
- Separates the REST client, order logic, validation, logging, and CLI layers.
- Logs API requests, responses, validation errors, API errors, and network failures.

## Setup

1. Create and activate a Binance Futures Testnet account.
2. Generate API credentials for the Futures Testnet.
3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate it:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Set your API credentials:

```bash
# Windows PowerShell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"

# macOS/Linux
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

## Run Examples

Run commands from the `trading_bot` directory.

### MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

### Custom log path

```bash
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.01 --price 2500 --log-file logs/eth_limit.log
```

## Output

The CLI prints:

- order request summary
- response details: `orderId`, `status`, `executedQty`, and `avgPrice`
- success or failure message

## Logging

Logs are written to `logs/trading_bot.log` by default.

Example log files are included in `logs/sample_market_order.log` and `logs/sample_limit_order.log` to demonstrate the expected logging format. These are sanitized examples; generate real logs by running the MARKET and LIMIT commands with your own Binance Futures Testnet credentials.

## Assumptions

- This project targets Binance USDT-M Futures Testnet only.
- LIMIT orders use `timeInForce=GTC`.
- API credentials are read from `BINANCE_API_KEY` and `BINANCE_API_SECRET`.
- The submitted quantity and price must also satisfy Binance symbol filters. If they do not, Binance returns a clear API error and the app logs it.

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  cli.py
  logs/
    sample_market_order.log
    sample_limit_order.log
  README.md
  requirements.txt
```


# Binance USD-M Futures Bot 🤖

A modular, production-ready Python bot for placing **Market** and **Limit** orders on the **Binance USD-M Futures** exchange (Testnet or Mainnet).

---

## Features

| Feature | Details |
|---|---|
| Order types | MARKET, LIMIT (GTC / IOC / FOK) |
| Sides | BUY, SELL |
| CLI | Interactive menu-driven interface |
| Validation | Symbol, side, quantity, price, order type |
| Retries | Exponential-backoff retry on 429 / 5xx |
| Logging | Console + rotating file (`logs/bot.log`) |
| Config | `.env` file — no hard-coded credentials |

---

## Project Structure

```
binance_futures_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # UMFutures client factory + retry helper
│   ├── logging_config.py    # Centralized logging setup
│   ├── orders.py            # Market / Limit / Cancel / Balance calls
│   └── validators.py        # Input validation helpers
├── logs/                    # Auto-created at runtime
│   └── bot.log              # Rotating log (max 5 MB × 3 files)
├── .env                     # Your credentials (not committed)
├── .env.example             # Template for .env
├── cli.py                   # Entry point — interactive CLI
├── generate_sample_logs.py  # Script to generate sample MARKET + LIMIT order logs
└── requirements.txt         # Python dependencies
```

---

## Quick Start

### 1. Clone / navigate to the project

```bash
cd binance_futures_bot
```

### 2. Create and activate a virtual environment (recommended)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and fill in your **Binance Futures Testnet** API key and secret:

```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
USE_TESTNET=true
LOG_LEVEL=INFO
```

> **Testnet credentials** are obtained from https://testnet.binancefuture.com

### 5. Run the interactive bot

```bash
python cli.py
```

---

## Menu Overview

```
╔══════════════════════════════════════╗
║    Binance USD-M Futures Bot v1.0   ║
╚══════════════════════════════════════╝
  [1] Place MARKET order
  [2] Place LIMIT  order
  [3] View open orders
  [4] Cancel an order
  [5] Account balance
  [0] Exit
```

---

## How to Run — Examples

### Example 1: Place a MARKET BUY order

```
$ python cli.py

  Select an option: 1

  Symbol (e.g. BTCUSDT) [BTCUSDT]:
  Side   (BUY/SELL): BUY
  Quantity: 0.002

✅  Market order placed successfully:
{
  "orderId": 12999902236,
  "symbol": "BTCUSDT",
  "status": "NEW",
  "type": "MARKET",
  "side": "BUY",
  "origQty": "0.002",
  "price": "0.00",
  "timeInForce": "GTC"
}
```

> **Note:** On the Testnet, MARKET orders may briefly show `status: "NEW"` before becoming `"FILLED"`.

---

### Example 2: Place a LIMIT BUY order

```
  Select an option: 2

  Symbol (e.g. BTCUSDT) [BTCUSDT]:
  Side   (BUY/SELL): BUY
  Quantity: 0.002
  Price: 63000
  Time-in-force (GTC/IOC/FOK) [GTC]:

✅  Limit order placed successfully:
{
  "orderId": 12999902238,
  "symbol": "BTCUSDT",
  "status": "NEW",
  "type": "LIMIT",
  "side": "BUY",
  "origQty": "0.002",
  "price": "63000.00",
  "timeInForce": "GTC"
}
```

> The order sits open (GTC) and will fill once the market price reaches $63,000.

---

### Example 3: Check account balance

```
  Select an option: 5

💰  Account balances:
[
  {
    "asset": "USDT",
    "balance": "10000.00000000",
    "availableBalance": "9800.00000000"
  }
]
```

---

### Example 4: View open orders

```
  Select an option: 3

  Symbol (e.g. BTCUSDT) [BTCUSDT]:

📋  Open orders for BTCUSDT:
[
  {
    "orderId": 12999902238,
    "symbol": "BTCUSDT",
    "type": "LIMIT",
    "side": "BUY",
    "price": "63000.00",
    "origQty": "0.002",
    "status": "NEW"
  }
]
```

---

### Example 5: Cancel an open order

```
  Select an option: 4

  Symbol   (e.g. BTCUSDT) [BTCUSDT]:
  Order ID: 12999902238

✅  Order cancelled:
{
  "orderId": 12999902238,
  "status": "CANCELED"
}
```

---

### Generating Sample Logs (non-interactive)

A helper script places one MARKET and one LIMIT order automatically:

```bash
python generate_sample_logs.py
```

Output is appended to `logs/bot.log`.

---

## Configuration Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `BINANCE_API_KEY` | ✅ | — | Binance API key |
| `BINANCE_API_SECRET` | ✅ | — | Binance API secret |
| `USE_TESTNET` | ❌ | `true` | `true` = Testnet, `false` = Mainnet |
| `LOG_LEVEL` | ❌ | `INFO` | Python logging level (DEBUG/INFO/WARNING/ERROR) |

---

## Logging

All logs are written to **`logs/bot.log`** (rotating, max 5 MB × 3 files) and also printed to the console.

Log format:
```
2026-03-28 00:08:21 | INFO  | bot.orders | MARKET order accepted | orderId=12999902236 status=NEW
2026-03-28 00:08:21 | INFO  | bot.orders | LIMIT order accepted  | orderId=12999902238 status=NEW
```

---

## Assumptions

1. **Testnet by default**: `USE_TESTNET=true` is the default. Switch to `false` for live trading — do this only after thorough testing.
2. **Minimum order notional**: Binance Futures requires a minimum notional value of **$100 per order**. For BTCUSDT at ~$85,000, the minimum quantity is ~`0.002` BTC.
3. **LIMIT price floor**: Binance enforces a minimum LIMIT price floor per symbol. For BTCUSDT on the testnet this was observed at ~$62,546. Any price below this is rejected by the exchange.
4. **Quantity precision**: Quantities are validated as positive decimals. Exchange-specific precision (lot size filters) is enforced by the API itself.
5. **Authentication**: The bot requires API Key + Secret from the [Binance Futures Testnet](https://testnet.binancefuture.com). These are distinct from mainnet keys.
6. **Python version**: Requires **Python 3.10+** (uses `str | float` union type hints).
7. **No position management**: This bot only places and queries orders. Position sizing, stop-losses, and take-profits are out of scope.
8. **Retry logic**: The client retries on HTTP 429, 500, 502, 503, 504 with exponential backoff (up to 3 attempts). Non-retryable errors (e.g., -4164 min notional) raise immediately.

---

## Security Notes

- **Never** commit your `.env` file to version control.
- Add `.env` to your `.gitignore`.
- Test extensively on the Testnet before enabling `USE_TESTNET=false`.
- Rotate your API keys if they are ever exposed.

---

## License

MIT

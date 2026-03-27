"""
cli.py
------
Interactive command-line interface for the Binance Futures Bot.
Reads API credentials from .env, offers a menu-driven interface.
"""

import os
import sys
import json
from pathlib import Path

from dotenv import load_dotenv
from binance.error import ClientError

from bot.logging_config import setup_logging, get_logger
from bot.client import create_client
from bot.validators import ValidationError
from bot import orders

# ── Bootstrap ────────────────────────────────────────────────────────────────
# Load .env from the project root (one level above this file's directory)
_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH)

setup_logging(level=os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger(__name__)

# ─────────────────────────────────────────────────────────────────────────────

MENU = """
╔══════════════════════════════════════╗
║    Binance USD-M Futures Bot v1.0   ║
╚══════════════════════════════════════╝
  [1] Place MARKET order
  [2] Place LIMIT  order
  [3] View open orders
  [4] Cancel an order
  [5] Account balance
  [0] Exit
"""


def _prompt(label: str, default: str = "") -> str:
    """Prompt the user, showing an optional default value."""
    hint = f" [{default}]" if default else ""
    value = input(f"  {label}{hint}: ").strip()
    return value if value else default


def _print_json(data) -> None:
    """Pretty-print API response data."""
    print(json.dumps(data, indent=2))


# ── Menu Actions ──────────────────────────────────────────────────────────────

def action_market_order(client) -> None:
    symbol = _prompt("Symbol (e.g. BTCUSDT)", "BTCUSDT")
    side   = _prompt("Side   (BUY/SELL)")
    qty    = _prompt("Quantity")
    try:
        resp = orders.place_market_order(client, symbol, side, qty)
        print("\n✅  Market order placed successfully:")
        _print_json(resp)
    except (ValidationError, ClientError) as exc:
        print(f"\n❌  Error: {exc}")


def action_limit_order(client) -> None:
    symbol = _prompt("Symbol (e.g. BTCUSDT)", "BTCUSDT")
    side   = _prompt("Side   (BUY/SELL)")
    qty    = _prompt("Quantity")
    price  = _prompt("Price")
    tif    = _prompt("Time-in-force (GTC/IOC/FOK)", "GTC")
    try:
        resp = orders.place_limit_order(client, symbol, side, qty, price, tif)
        print("\n✅  Limit order placed successfully:")
        _print_json(resp)
    except (ValidationError, ClientError) as exc:
        print(f"\n❌  Error: {exc}")


def action_open_orders(client) -> None:
    symbol = _prompt("Symbol (e.g. BTCUSDT)", "BTCUSDT")
    try:
        resp = orders.get_open_orders(client, symbol)
        if resp:
            print(f"\n📋  Open orders for {symbol.upper()}:")
            _print_json(resp)
        else:
            print(f"\n📭  No open orders for {symbol.upper()}.")
    except (ValidationError, ClientError) as exc:
        print(f"\n❌  Error: {exc}")


def action_cancel_order(client) -> None:
    symbol   = _prompt("Symbol   (e.g. BTCUSDT)", "BTCUSDT")
    order_id = _prompt("Order ID")
    try:
        resp = orders.cancel_order(client, symbol, int(order_id))
        print("\n✅  Order cancelled:")
        _print_json(resp)
    except (ValidationError, ClientError, ValueError) as exc:
        print(f"\n❌  Error: {exc}")


def action_balance(client) -> None:
    try:
        resp = orders.get_account_balance(client)
        # Filter to non-zero balances for readability
        non_zero = [b for b in resp if float(b.get("balance", 0)) != 0]
        data = non_zero if non_zero else resp
        print("\n💰  Account balances:")
        _print_json(data)
    except ClientError as exc:
        print(f"\n❌  Error: {exc}")


# ── Main Loop ─────────────────────────────────────────────────────────────────

ACTIONS = {
    "1": action_market_order,
    "2": action_limit_order,
    "3": action_open_orders,
    "4": action_cancel_order,
    "5": action_balance,
}


def main() -> None:
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    testnet    = os.getenv("USE_TESTNET", "true").lower() not in {"false", "0", "no"}

    if not api_key or not api_secret:
        print(
            "❌  BINANCE_API_KEY and BINANCE_API_SECRET must be set in the .env file.\n"
            "    Copy .env.example → .env and fill in your testnet credentials."
        )
        sys.exit(1)

    logger.info("Starting Binance Futures Bot | testnet=%s", testnet)
    client = create_client(api_key, api_secret, testnet=testnet)

    while True:
        print(MENU)
        choice = input("  Select an option: ").strip()

        if choice == "0":
            print("\n👋  Bye!\n")
            logger.info("Bot exited by user.")
            break
        elif choice in ACTIONS:
            print()
            ACTIONS[choice](client)
        else:
            print("\n⚠️   Invalid option. Please select 0–5.")

        input("\n  Press Enter to continue...")


if __name__ == "__main__":
    main()

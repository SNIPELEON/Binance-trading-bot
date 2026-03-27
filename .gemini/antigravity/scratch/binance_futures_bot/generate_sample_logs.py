"""
generate_sample_logs.py
-----------------------
Runs one MARKET order and one LIMIT order against the Binance Futures Testnet
to produce real log entries in logs/bot.log for submission purposes.

Usage:
    python generate_sample_logs.py
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from binance.error import ClientError

from bot.logging_config import setup_logging, get_logger
from bot.client import create_client
from bot import orders

# ── Bootstrap ─────────────────────────────────────────────────────────────────
_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH)

setup_logging(level=os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
SYMBOL      = "BTCUSDT"
QTY         = "0.002"        # ~$170 notional at ~$85k BTC — above $100 minimum
LIMIT_PRICE = "63000"        # Above exchange floor (62546.30), sits as open GTC order


def main():
    api_key    = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    testnet    = os.getenv("USE_TESTNET", "true").lower() not in {"false", "0", "no"}

    if not api_key or not api_secret:
        logger.error("BINANCE_API_KEY / BINANCE_API_SECRET not set in .env")
        return

    logger.info("=== Sample Log Generator — Starting (testnet=%s) ===", testnet)
    client = create_client(api_key, api_secret, testnet=testnet)

    # ── 1. MARKET BUY ─────────────────────────────────────────────────────────
    logger.info("--- Test 1: MARKET BUY %s %s ---", QTY, SYMBOL)
    try:
        resp = orders.place_market_order(client, SYMBOL, "BUY", QTY)
        logger.info(
            "MARKET order FILLED | orderId=%s avgPrice=%s executedQty=%s",
            resp.get("orderId"),
            resp.get("avgPrice"),
            resp.get("executedQty"),
        )
        print(f"\n✅  MARKET BUY placed: orderId={resp.get('orderId')}")
    except ClientError as exc:
        logger.error("MARKET BUY failed | code=%s msg=%s", exc.error_code, exc.error_message)
        print(f"\n❌  MARKET BUY error: {exc.error_message}")

    # ── 2. LIMIT SELL ─────────────────────────────────────────────────────────
    logger.info("--- Test 2: LIMIT BUY %s %s @ %s (GTC) ---", QTY, SYMBOL, LIMIT_PRICE)
    try:
        resp = orders.place_limit_order(client, SYMBOL, "BUY", QTY, LIMIT_PRICE, "GTC")
        logger.info(
            "LIMIT order ACCEPTED | orderId=%s status=%s price=%s qty=%s",
            resp.get("orderId"),
            resp.get("status"),
            resp.get("price"),
            resp.get("origQty"),
        )
        print(f"\n✅  LIMIT BUY placed: orderId={resp.get('orderId')} status={resp.get('status')}")
    except ClientError as exc:
        logger.error("LIMIT BUY failed | code=%s msg=%s", exc.error_code, exc.error_message)
        print(f"\n❌  LIMIT BUY error: {exc.error_message}")

    logger.info("=== Sample Log Generator — Done ===")
    print("\n📄  Logs written to logs/bot.log")


if __name__ == "__main__":
    main()

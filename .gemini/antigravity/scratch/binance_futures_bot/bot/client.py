"""
client.py
---------
Wraps the python-binance UMFutures client with automatic credential loading
and a thin retry layer for transient HTTP errors.
"""

import time
from binance.um_futures import UMFutures

from bot.logging_config import get_logger

logger = get_logger(__name__)

# Binance Futures Testnet base URL
TESTNET_BASE_URL = "https://testnet.binancefuture.com"

# Retryable HTTP status codes
RETRYABLE_CODES = {429, 500, 502, 503, 504}


def create_client(api_key: str, api_secret: str, testnet: bool = True) -> UMFutures:
    """
    Create and return a configured UMFutures client.

    Args:
        api_key:    Binance API key.
        api_secret: Binance API secret.
        testnet:    If True, point at the Futures Testnet endpoint.

    Returns:
        An authenticated UMFutures client instance.
    """
    base_url = TESTNET_BASE_URL if testnet else None
    client = UMFutures(key=api_key, secret=api_secret, base_url=base_url)
    mode = "TESTNET" if testnet else "MAINNET"
    logger.info("UMFutures client created [%s]", mode)
    return client


def safe_request(func, *args, retries: int = 3, backoff: float = 1.0, **kwargs):
    """
    Execute a client API call with exponential-backoff retries on transient errors.

    Args:
        func:    The client method to call.
        *args:   Positional arguments forwarded to *func*.
        retries: Maximum number of retry attempts.
        backoff: Initial sleep duration in seconds (doubles each attempt).
        **kwargs: Keyword arguments forwarded to *func*.

    Returns:
        The API response dict.

    Raises:
        Exception: Re-raises the last exception after exhausting retries.
    """
    attempt = 0
    last_exc: Exception | None = None

    while attempt <= retries:
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            status = getattr(exc, "status_code", None)
            if status in RETRYABLE_CODES or status is None:
                wait = backoff * (2 ** attempt)
                logger.warning(
                    "Request failed (attempt %d/%d): %s — retrying in %.1fs",
                    attempt + 1,
                    retries + 1,
                    exc,
                    wait,
                )
                time.sleep(wait)
                attempt += 1
            else:
                # Non-retryable error — raise immediately
                raise

    logger.error("All %d retry attempts exhausted.", retries + 1)
    raise last_exc

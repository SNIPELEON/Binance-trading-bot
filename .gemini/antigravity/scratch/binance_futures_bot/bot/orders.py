"""
orders.py
---------
High-level order placement functions for Binance USD-M Futures.
Supports MARKET and LIMIT orders on both BUY and SELL sides.
"""

from decimal import Decimal

from binance.um_futures import UMFutures
from binance.error import ClientError

from bot.client import safe_request
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    ValidationError,
)
from bot.logging_config import get_logger

logger = get_logger(__name__)


def place_market_order(
    client: UMFutures,
    symbol: str,
    side: str,
    quantity: str | float,
) -> dict:
    """
    Place a MARKET order on USD-M Futures.

    Args:
        client:   Authenticated UMFutures client.
        symbol:   Trading pair, e.g. 'BTCUSDT'.
        side:     'BUY' or 'SELL'.
        quantity: Order quantity (in base asset units).

    Returns:
        Raw API response dict.

    Raises:
        ValidationError: On invalid inputs.
        ClientError:     On API rejection.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    qty: Decimal = validate_quantity(str(quantity))

    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": str(qty),
    }

    logger.info(
        "Placing MARKET order | symbol=%s side=%s qty=%s",
        symbol,
        side,
        qty,
    )

    try:
        response = safe_request(client.new_order, **params)
        logger.info(
            "MARKET order accepted | orderId=%s status=%s",
            response.get("orderId"),
            response.get("status"),
        )
        return response
    except ClientError as exc:
        logger.error(
            "MARKET order rejected by API | code=%s msg=%s",
            exc.error_code,
            exc.error_message,
        )
        raise


def place_limit_order(
    client: UMFutures,
    symbol: str,
    side: str,
    quantity: str | float,
    price: str | float,
    time_in_force: str = "GTC",
) -> dict:
    """
    Place a LIMIT order on USD-M Futures.

    Args:
        client:        Authenticated UMFutures client.
        symbol:        Trading pair, e.g. 'BTCUSDT'.
        side:          'BUY' or 'SELL'.
        quantity:      Order quantity (in base asset units).
        price:         Limit price.
        time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        Raw API response dict.

    Raises:
        ValidationError: On invalid inputs.
        ClientError:     On API rejection.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    qty: Decimal = validate_quantity(str(quantity))
    lmt_price: Decimal = validate_price(str(price))

    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": str(qty),
        "price": str(lmt_price),
        "timeInForce": time_in_force.upper(),
    }

    logger.info(
        "Placing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol,
        side,
        qty,
        lmt_price,
        time_in_force,
    )

    try:
        response = safe_request(client.new_order, **params)
        logger.info(
            "LIMIT order accepted | orderId=%s status=%s",
            response.get("orderId"),
            response.get("status"),
        )
        return response
    except ClientError as exc:
        logger.error(
            "LIMIT order rejected by API | code=%s msg=%s",
            exc.error_code,
            exc.error_message,
        )
        raise


def get_open_orders(client: UMFutures, symbol: str) -> list[dict]:
    """
    Retrieve all open orders for a symbol.

    Args:
        client: Authenticated UMFutures client.
        symbol: Trading pair, e.g. 'BTCUSDT'.

    Returns:
        List of open order dicts.
    """
    symbol = validate_symbol(symbol)
    logger.info("Fetching open orders for %s", symbol)
    return safe_request(client.get_orders, symbol=symbol)


def cancel_order(client: UMFutures, symbol: str, order_id: int) -> dict:
    """
    Cancel a specific open order.

    Args:
        client:   Authenticated UMFutures client.
        symbol:   Trading pair, e.g. 'BTCUSDT'.
        order_id: The order ID to cancel.

    Returns:
        Raw API response dict.
    """
    symbol = validate_symbol(symbol)
    logger.info("Cancelling order %s for %s", order_id, symbol)
    return safe_request(client.cancel_order, symbol=symbol, orderId=order_id)


def get_account_balance(client: UMFutures) -> list[dict]:
    """
    Retrieve futures account balance for all assets.

    Args:
        client: Authenticated UMFutures client.

    Returns:
        List of asset balance dicts.
    """
    logger.info("Fetching account balance")
    return safe_request(client.balance)

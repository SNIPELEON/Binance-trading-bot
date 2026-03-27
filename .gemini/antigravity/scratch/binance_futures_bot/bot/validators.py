"""
validators.py
-------------
Input validation helpers used by the CLI and orders layer.
"""

from decimal import Decimal, InvalidOperation

from bot.logging_config import get_logger

logger = get_logger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when user-supplied input fails validation."""


def validate_symbol(symbol: str) -> str:
    """
    Normalise and validate a trading pair symbol.

    Args:
        symbol: Raw symbol string (e.g. 'btcusdt', 'BTCUSDT').

    Returns:
        Upper-cased symbol string.

    Raises:
        ValidationError: If the symbol is empty or contains spaces.
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol must not be empty.")
    if " " in symbol:
        raise ValidationError(f"Symbol '{symbol}' must not contain spaces.")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Upper-cased side string.

    Raises:
        ValidationError: If *side* is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET' or 'LIMIT' (case-insensitive).

    Returns:
        Upper-cased order type string.

    Raises:
        ValidationError: If *order_type* is invalid.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str) -> Decimal:
    """
    Validate and parse order quantity.

    Args:
        quantity: Numeric string representing the order quantity.

    Returns:
        Positive Decimal value.

    Raises:
        ValidationError: If *quantity* is not a valid positive number.
    """
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValidationError(f"Quantity '{quantity}' is not a valid number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be positive, got {qty}.")
    return qty


def validate_price(price: str) -> Decimal:
    """
    Validate and parse limit order price.

    Args:
        price: Numeric string representing the limit price.

    Returns:
        Positive Decimal value.

    Raises:
        ValidationError: If *price* is not a valid positive number.
    """
    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValidationError(f"Price '{price}' is not a valid number.")
    if p <= 0:
        raise ValidationError(f"Price must be positive, got {p}.")
    return p

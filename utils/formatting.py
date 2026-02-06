"""Formatting utilities for numbers, dates, and financial data."""

import math
from typing import Optional


def fmt_number(value, decimals=1, prefix="", suffix="") -> str:
    """Format a number with optional prefix/suffix."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    try:
        value = float(value)
        if abs(value) >= 1e12:
            return f"{prefix}{value / 1e12:,.{decimals}f}T{suffix}"
        elif abs(value) >= 1e9:
            return f"{prefix}{value / 1e9:,.{decimals}f}B{suffix}"
        elif abs(value) >= 1e6:
            return f"{prefix}{value / 1e6:,.{decimals}f}M{suffix}"
        elif abs(value) >= 1e3:
            return f"{prefix}{value / 1e3:,.{decimals}f}K{suffix}"
        else:
            return f"{prefix}{value:,.{decimals}f}{suffix}"
    except (TypeError, ValueError):
        return "N/A"


def fmt_currency(value, decimals=1) -> str:
    """Format as currency."""
    return fmt_number(value, decimals=decimals, prefix="$")


def fmt_percent(value, decimals=1) -> str:
    """Format as percentage. Expects value in decimal form (0.15 = 15%)."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    try:
        return f"{float(value) * 100:,.{decimals}f}%"
    except (TypeError, ValueError):
        return "N/A"


def fmt_ratio(value, decimals=2) -> str:
    """Format as a ratio."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "N/A"
    try:
        return f"{float(value):,.{decimals}f}x"
    except (TypeError, ValueError):
        return "N/A"


def safe_div(numerator, denominator, default=None) -> Optional[float]:
    """Safe division that returns default on zero/None denominator."""
    try:
        if denominator is None or denominator == 0:
            return default
        return float(numerator) / float(denominator)
    except (TypeError, ValueError):
        return default


def pct_change(new_val, old_val) -> Optional[float]:
    """Calculate percentage change between two values."""
    return safe_div(new_val - old_val, abs(old_val))

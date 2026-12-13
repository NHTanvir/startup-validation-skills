"""Strict number parsing: ambiguous input is an error, never a guess."""

from __future__ import annotations

import argparse
import math
import re

DECIMAL_CHOICES = ("dot", "comma")

_PLAIN = re.compile(r"^[+-]?\d+(\.\d+)?$")
_DOT_GROUPED = re.compile(r"^[+-]?\d{1,3}(,\d{3})+(\.\d+)?$")
_COMMA_PLAIN = re.compile(r"^[+-]?\d+(,\d+)?$")
_COMMA_GROUPED = re.compile(r"^[+-]?\d{1,3}(\.\d{3})+(,\d+)?$")


class NumberError(ValueError):
    """Raised when a value is not a clear, finite number."""


def parse_number(value: object, decimal: str | None = None) -> float:
    """Parse a number; strings with a comma need an explicit decimal style."""
    if isinstance(value, bool):
        raise NumberError(f"{value!r} is a boolean, not a number")
    if isinstance(value, (int, float)):
        result = float(value)
    elif isinstance(value, str):
        result = _parse_text(value, decimal)
    else:
        raise NumberError(f"{value!r} is not a number")
    if not math.isfinite(result):
        raise NumberError(f"{value!r} is not a finite number")
    return result


def _parse_text(raw: str, decimal: str | None) -> float:
    text = raw.strip().replace(" ", "").replace(" ", "")
    for symbol in ("$", "€", "£", "%"):
        text = text.replace(symbol, "")
    if not text:
        raise NumberError("empty value")
    if decimal is None:
        if "," in text:
            raise NumberError(
                f"{raw!r} is ambiguous: pass --decimal dot (1,250 = 1250) or --decimal comma (12,50 = 12.5)"
            )
        if _PLAIN.match(text):
            return float(text)
    elif decimal == "dot":
        if _PLAIN.match(text) or _DOT_GROUPED.match(text):
            return float(text.replace(",", ""))
    elif decimal == "comma":
        if _COMMA_PLAIN.match(text) or _COMMA_GROUPED.match(text):
            return float(text.replace(".", "").replace(",", "."))
    else:
        raise NumberError(f"unknown decimal style {decimal!r}; use dot or comma")
    style = decimal or "dot (default)"
    raise NumberError(f"{raw!r} is not a valid number for decimal style {style}")


def add_decimal_argument(parser: argparse.ArgumentParser) -> None:
    """Add the shared --decimal flag to a CLI parser."""
    parser.add_argument(
        "--decimal",
        choices=DECIMAL_CHOICES,
        default=None,
        help="decimal separator used in text numbers; required when any value contains a comma",
    )

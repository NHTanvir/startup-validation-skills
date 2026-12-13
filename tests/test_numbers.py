import pytest

from shared.numbers import NumberError, parse_number


def test_decimal_comma_flag() -> None:
    assert parse_number("12,50", "comma") == 12.5
    assert parse_number("1.250,75", "comma") == 1250.75
    with pytest.raises(NumberError):
        parse_number("12,50")
    with pytest.raises(NumberError):
        parse_number("12,50", "dot")


def test_ambiguous_number_rejected() -> None:
    with pytest.raises(NumberError, match="ambiguous"):
        parse_number("1,250")
    assert parse_number("1,250", "dot") == 1250


def test_plain_numbers_and_rejects() -> None:
    assert parse_number("49") == 49
    assert parse_number(" $49.00 ") == 49
    assert parse_number(3) == 3.0
    for bad in ("", "abc", "1.2.3", True, None, float("nan")):
        with pytest.raises(NumberError):
            parse_number(bad)

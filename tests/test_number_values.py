from string import digits

import pytest

from src.controller.controller import _get_allowed_number_tokens


CLOSING_BRACE = 14
EOS = 15


@pytest.fixture
def encoded_values() -> dict[str, int]:
    """Provide a fresh vocabulary with synthetic token IDs."""
    return {
        "0": 0, "1": 1, "2": 2, "3": 3, "4": 4,
        "5": 5, "6": 6, "7": 7, "8": 8, "9": 9,
        ".": 10, "-": 11, "+": 12, "e": 13,
    }


@pytest.mark.parametrize(
    "prefix, expected, can_stop",
    [
        ("", digits + "-", False),
        ("-", digits, False),
        ("0", ".e", True),
        ("-0", ".e", True),
        ("7", digits + ".e", True),
        ("340", digits + ".e", True),
        ("-90", digits + ".e", True),
        ("18.", digits, False),
        ("3.14", digits + "e", True),
        ("0.0", digits + "e", True),
        ("-0.007", digits + "e", True),
        ("6e", digits + "+-", False),
        ("-42e", digits + "+-", False),
        ("9e-", digits, False),
        ("-13e-", digits, False),
        ("75e+", digits, False),
        ("1e8", digits, True),
        ("56e-12", digits, True),
        ("6.02e23", digits, True),
        ("-0.85e+0", digits, True),
    ],
)
def test_number_tokens(
    prefix: str, expected: str, can_stop: bool, encoded_values: dict[str, int]
) -> None:
    """Check all allowed next tokens without loading the language model."""
    generated = [encoded_values[char] for char in prefix]
    allowed = _get_allowed_number_tokens(
        encoded_values, generated, {EOS, CLOSING_BRACE}
    )
    expected_ids = {encoded_values[char] for char in expected}
    if can_stop:
        expected_ids.update({EOS, CLOSING_BRACE})
    assert allowed == expected_ids


@pytest.mark.parametrize(
    "prefix, expected, can_stop",
    [
        ("", digits + "-", False),
        ("-", digits, False),
        ("0", "e", True),
        ("-0", "e", True),
        ("8", digits + "e", True),
        ("120", digits + "e", True),
        ("-37", digits + "e", True),
        ("4e", digits + "+-", False),
        ("-50e", digits + "+-", False),
        ("13e+", digits, False),
        ("700e-", digits, False),
        ("6e2", digits, True),
    ],
)
def test_integer_tokens(
    prefix: str, expected: str, can_stop: bool, encoded_values: dict[str, int]
) -> None:
    """Check allowed continuations with no decimal point in the vocabulary."""
    encoded_values.pop(".")
    generated = [encoded_values[char] for char in prefix]
    allowed = _get_allowed_number_tokens(
        encoded_values, generated, {EOS, CLOSING_BRACE}
    )
    expected_ids = {encoded_values[char] for char in expected}
    if can_stop:
        expected_ids.update({EOS, CLOSING_BRACE})
    assert allowed == expected_ids

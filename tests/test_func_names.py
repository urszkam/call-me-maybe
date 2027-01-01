import pytest

from src.controller.controller import get_allowed_tokens, mask_logits


@pytest.fixture
def encoded_values() -> dict[str, int]:
    """Assign synthetic IDs to the tokens in the example names."""
    return {
        "fn": 0,
        "_add": 1,
        "_numbers": 2,
        "_g": 3,
        "reet": 4,
        "_reverse": 5,
        "_string": 6,
        "<stop>": 7,
    }


@pytest.mark.parametrize(
    "prefix, expected",
    [
        ([], {"fn"}),
        (["fn"], {"_add", "_g", "_reverse"}),
        (["fn", "_add"], {"_numbers"}),
        (["fn", "_g"], {"reet"}),
        (["fn", "_reverse"], {"_string"}),
        (["fn", "_g", "reet"], {"<stop>"}),
        (["fn", "_add", "reet"], set()),
    ],
)
def test_function_name_tokens(
    prefix: list[str], expected: set[str], encoded_values: dict[str, int]
) -> None:
    """Only matching names may contribute the next token."""
    functions = [
        ["fn", "_add", "_numbers"],
        ["fn", "_g", "reet"],
        ["fn", "_reverse", "_string"],
    ]
    tools = [[encoded_values[token] for token in name] for name in functions]
    generated = [encoded_values[token] for token in prefix]
    allowed = get_allowed_tokens(tools, generated, encoded_values["<stop>"])
    assert allowed == {encoded_values[token] for token in expected}


def test_name_prefix_of_another_name(encoded_values: dict[str, int]) -> None:
    """The name fn_add can still continue to fn_add_numbers."""
    short_name = [encoded_values["fn"], encoded_values["_add"]]
    numbers = encoded_values["_numbers"]
    tools = [short_name, short_name + [numbers]]
    allowed = get_allowed_tokens(tools, short_name, encoded_values["<stop>"])
    assert numbers in allowed


def test_can_stop_at_shorter_name(encoded_values: dict[str, int]) -> None:
    """Allow stopping at fn_add even when fn_add_numbers is available."""
    short_name = [encoded_values["fn"], encoded_values["_add"]]
    numbers = encoded_values["_numbers"]
    tools = [short_name, short_name + [numbers]]
    allowed = get_allowed_tokens(tools, short_name, encoded_values["<stop>"])
    assert allowed == {encoded_values["<stop>"], numbers}


def test_mask_function_name_logits(encoded_values: dict[str, int]) -> None:
    """Mask a high score for _string when only _numbers can follow fn_add."""
    numbers = encoded_values["_numbers"]
    string = encoded_values["_string"]
    scores = [0.0] * len(encoded_values)
    scores[numbers] = -2.0
    scores[string] = 9.0
    masked = mask_logits(scores, {numbers})
    assert masked[string] == float("-inf")
    assert masked[numbers] == -2.0
    assert masked.index(max(masked)) == numbers

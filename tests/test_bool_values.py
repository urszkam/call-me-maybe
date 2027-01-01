import pytest

from src.controller.controller import _get_allowed_bool_tokens


@pytest.mark.parametrize(
    "generated, expected",
    [
        ([], {0, 1}),
        ([0], {2}),
        ([1], {2}),
    ],
)
def test_bool_tokens(generated: list[int], expected: set[int]) -> None:
    """Allow either boolean initially and stop after one token."""
    encoded_values = {"true": 0, "false": 1}
    allowed = _get_allowed_bool_tokens(encoded_values, generated, eos_token_id=2)
    assert allowed == expected

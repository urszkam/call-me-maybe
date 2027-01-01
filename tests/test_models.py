import pytest

from typing import Any
from pydantic import ValidationError

from src.model import Parameter, UserPrompt, FunctionDefinition


def test_valid_parameter() -> None:
    """Test successful initialization with standard and default values."""
    param = Parameter.model_validate({
        "name":"a",
        "type": "number"
    })

    assert param.name == "a"
    assert param.type == "number"


@pytest.mark.parametrize(
    "type_",
    [
        ("string"),
        ("number"),
        ("boolean"),
        ("array"),
        ("boolean"),
        ("object")
    ],
)
def test_valid_parameter_types(type_: str) -> None:
    """Test successful initialization with valid parameter types."""
    param = Parameter(name="a", type=type_)

    assert param.type == type_


@pytest.mark.parametrize(
    "type_",
    [
        ("str"),
        ("float"),
        ("dictionary")
    ],
)
def test_invalid_parameter_types(type_: str) -> None:
    """Test successful initialization with standard and default values."""

    with pytest.raises(ValidationError) as err:
        Parameter(name="a", type=type_)

    assert "Provided function parameter type not recognized" in str(err.value)


def test_invalid_parameter_missing_name() -> None:
    """Test successful initialization with standard and default values."""

    with pytest.raises(ValidationError) as err:
        Parameter.model_validate({
            "type": "string"
        })

    assert "type=missing" in str(err.value)


def test_invalid_parameter_missing_type() -> None:
    """Test successful initialization with standard and default values."""

    with pytest.raises(ValidationError) as err:
        Parameter.model_validate({
            "name": "a"
        })

    assert "type=missing" in str(err.value)


@pytest.mark.parametrize(
    "type_, value",
    [
        ("string", "example"),
        ("number", 6.66),
        ("boolean", False),
        ("array", [4,5,"hello"]),
        ("object", {"key": "value"})
    ],
)
def test_valid_parameter_values(type_: str, value: Any) -> None:
    """Test successful initialization with standard and default values."""

    param = Parameter(name="a", type=type_)
    param.set_value(value)

    assert param.value == value


@pytest.mark.parametrize(
    "type_, value",
    [
        ("string", 10),
        ("number", "string"),
        ("object", ["key", "value"])
    ],
)
def test_invalid_parameter_values(type_: str, value: Any) -> None:
    """Test successful initialization with standard and default values."""
    with pytest.raises(ValidationError) as err:
        param = Parameter(name="a", type=type_)
        param.set_value(value)

    assert "Value of the parameter must match its type" in str(err.value)


def test_null_parameter() -> None:
    """Convert the JSON literal null and reject a quoted string."""
    param = Parameter(name="value", type="null")
    param.set_value("null")
    assert param.value is None
    with pytest.raises(ValidationError):
        param.set_value('"null"')


def test_valid_prompt() -> None:
    """Test successful initialization with standard and default values."""
    user_prompt = UserPrompt.model_validate({
        "prompt": "example prompt"
    })
    assert user_prompt.prompt == "example prompt"


def test_valid_function_definition() -> None:
    """Test successful initialization with standard and default values."""
    func_def = FunctionDefinition.model_validate({
        "name": "example name",
        "description": "Example desc.",
        "parameters": {
            "source_string": {"type": "string"},
            "regex": {"type": "string"},
            "replacement": {"type": "string"}
        },
        "returns": {"type": "string"}
    })
    assert func_def.name == "example name"
    assert func_def.description == "Example desc."
    assert len(func_def.parameters) == 3
    assert func_def.returns == "string"

@pytest.mark.parametrize(
    "type_",
    [
        ("string"),
        ("number"),
        ("boolean"),
        ("array"),
        ("boolean"),
        ("object")
    ],
)
def test_valid_function_definition_return(type_: str) -> None:
    """Test successful initialization with standard and default values."""
    func_def = FunctionDefinition.model_validate({
        "name": "example_name",
        "description": "Example_desc.",
        "parameters": {"a": {"type": "string"}},
        "returns": {"type": type_}
    })
    assert func_def.returns == type_


@pytest.mark.parametrize(
    "type_",
    [
        ("str"),
        ("float"),
        ("dictionary"),
        (str)
    ],
)
def test_invalid_function_definition_return(type_: str) -> None:
    """Test successful initialization with standard and default values."""
    with pytest.raises(ValidationError) as err:
        FunctionDefinition.model_validate({
            "name": "example_name",
            "description": "Example_desc.",
            "parameters": {"a": {"type": "string"}},
            "returns": {"type": type_}
        })
    assert (
        "Input should be a valid string" in str(err.value)
        or "Provided function return type not recognized" in str(err.value)
    )


@pytest.mark.parametrize(
    "parameters",
    [
        ({"type": "string"}),
        ({"param_name": {"incorrect_key": "string"}}),
        ({"param_name": {"type": "string", "additional_key": "number"}}),
        ({"param_name": "incorrect value"}),
    ],
)
def test_invalid_function_definition_param_schema(parameters: dict[str, Any]) -> None:
    """Test successful initialization with standard and default values."""
    with pytest.raises(ValidationError) as err:
        FunctionDefinition.model_validate({
            "name": "a",
            "description": "desc",
            "parameters": parameters,
            "returns": {"type": "number"}
        })
    assert "Incorrect function parameter value" in str(err.value)


@pytest.mark.parametrize(
    "schema",
    [
        ({"description": "desc","parameters": {"a": {"type": "string"}},"returns": {"type": "number"}}),
        ({"name": "a", "parameters": {"a": {"type": "string"}},"returns": {"type": "number"}}),
        ({"name": "a", "description": "desc","returns": {"type": "number"}}),
        ({"name": "a", "description": "desc","parameters": {"a": {"type": "string"}}}),
    ],
)
def test_invalid_function_definition_schema(schema: dict[str, Any]) -> None:
    """Test successful initialization with standard and default values."""
    with pytest.raises(ValidationError) as err:
        FunctionDefinition.model_validate(schema)
    assert "type=missing" in str(err.value)


def test_invalid_function_definition_extra_value() -> None:
    """Test successful initialization with standard and default values."""
    with pytest.raises(ValidationError) as err:
        FunctionDefinition.model_validate({
            "name": "a",
            "description": "desc",
            "parameters": {"a": {"type": "string"}},
            "returns": {"type": "number"},
            "extra": "value"
        })
    assert "Extra inputs are not permitted" in str(err.value)

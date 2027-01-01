from typing import Any
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    ValidationInfo,
    ValidationError,
    TypeAdapter
)

from src.constants import TYPE_MAPPING


class Parameter(BaseModel):
    """A parameter's name, type, and value."""

    model_config = ConfigDict(validate_assignment=True, extra="forbid")

    name: str = Field(..., description="Name of the input function parameter")
    type: str = Field(..., description="Type of the input function parameter")
    value: Any = Field(default=None)

    @field_validator("type")
    @classmethod
    def validate_type(cls, value: str) -> str:
        """Check the parameter type.

        Args:
            value: Type name.

        Returns:
            The same type name.

        Raises:
            ValueError: If the type is unsupported.
        """
        if value not in TYPE_MAPPING:
            raise ValueError("Provided function parameter type not recognized")

        return value

    @field_validator("value")
    @classmethod
    def validate_value(cls, value: Any, info: ValidationInfo) -> Any:
        """Check that the value matches the parameter type.

        Args:
            value: Parameter value.
            info: Validation context with the parameter type.

        Returns:
            The converted value, including None for JSON null.

        Raises:
            ValueError: If the value has the wrong type.
        """
        parameter_type: str | None = info.data.get("type")

        if value is None or parameter_type is None:
            return value

        expected_type = TYPE_MAPPING[parameter_type]
        adapter = TypeAdapter(expected_type)

        try:
            if parameter_type == "null" and isinstance(value, str):
                return adapter.validate_json(value)
            return adapter.validate_python(value)
        except ValidationError as e:
            raise ValueError(
                "Value of the parameter must match its type"
            ) from e

    def set_value(self, value: Any) -> None:
        """Set the parameter value.

        Args:
            value: New value.

        Raises:
            ValidationError: If the value has the wrong type.
        """
        self.value = value


class FunctionDefinition(BaseModel):
    """An available function and its signature."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., description="Name of the function")
    description: str = Field(..., description="Description of the function")
    parameters: list[Parameter] = Field(..., description="Function params")
    returns: str = Field(..., description="Types of returned values")

    @field_validator("parameters", mode="before")
    @classmethod
    def parse_parameters(cls, param_input: Any) -> Any:
        """Turn a parameter mapping into a list.

        Args:
            param_input: Raw parameter data.

        Returns:
            Name and type entries, or the unchanged input.

        Raises:
            ValueError: If an entry lacks a type or has extra fields.
        """
        params = []
        if isinstance(param_input, dict):
            try:
                for param_name, details in param_input.items():
                    if (not isinstance(details, dict)
                            or len(details.keys()) != 1
                            or "type" not in details.keys()):
                        raise AttributeError("Incorrect parameters structure.")
                    params.append({
                        "name": param_name,
                        "type": details.get("type")
                    })
                return params
            except (ValueError, AttributeError) as e:
                raise ValueError(f"Incorrect function parameter value: {e}.")

        return param_input

    @field_validator("returns", mode="before")
    @classmethod
    def parse_return_type(cls, returns_input: Any) -> Any:
        """Read the return type from its schema.

        Args:
            returns_input: Raw return type data.

        Returns:
            The type name or the unchanged input.

        Raises:
            ValueError: If the schema or type is invalid.
        """
        if isinstance(returns_input, dict):
            try:
                if (len(returns_input.keys()) != 1
                        or "type" not in returns_input.keys()):
                    raise AttributeError("Incorrect return type schema.")

                if (type_ := returns_input.get("type")) not in TYPE_MAPPING:
                    raise ValueError(
                        "Provided function return type not recognized")

                return type_
            except (ValueError, AttributeError) as e:
                raise ValueError(f"Returned type not recognized: {e}.")

        return returns_input


class UserPrompt(BaseModel):
    """The text of a user request."""

    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(..., description="Content of user prompt")


class Output(BaseModel):
    """The request and its selected function call."""

    model_config = ConfigDict(extra="forbid")

    prompt: str = Field()
    name: str = Field()
    parameters: dict[str, Any] = Field()

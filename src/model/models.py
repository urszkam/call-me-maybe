from typing import Any
from pydantic import (
    BaseModel,
    ConfigDict,
    Field, 
    field_validator,
    model_validator,
    ValidationInfo
)

from src.constants import TYPE_MAPPING


class Parameter(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    name: str = Field(..., description="Name of the input function parameter")
    type: str = Field(..., description="Type of the input function parameter")
    value: Any = Field(default = None)


    @field_validator("type")
    @classmethod
    def validate_type(cls, value: str) -> str:
        if value not in TYPE_MAPPING:
            raise ValueError("Provided function parameter type not recognized")

        return value


    @field_validator("value")
    @classmethod
    def validate_value(cls, value: Any, info: ValidationInfo) -> Any:
        parameter_type = info.data.get("type")

        if value is None or parameter_type is None:
            return value

        if not isinstance(value, TYPE_MAPPING[parameter_type]):
            raise ValueError("Value of the parameter must match its type")

        return value



    def set_value(self, value: Any) -> None:
        self.value = value

class FunctionDefinition(BaseModel):
    name: str = Field(..., description="Name of the function")
    description: str = Field(..., description="Description of the function")
    parameters: list[Parameter]  = Field(..., description="Function parameters")
    returns: list[str] = Field(..., description="Types of returned values")

    @field_validator("parameters", mode="before")
    @classmethod
    def parse_parameters(cls, param_input: Any) -> Any:
        """Converts an 'x,y' string into an integer tuple before validation.

        Args:
            param_input (Any): Raw input from the config file (string or tuple).

        Returns:
            Any: Parsed tuple of integers `(x, y)`

        Raises:
            ValueError: .
        """
        params = []
        if isinstance(param_input, dict):
            try:
                for param_name, details in param_input.items():
                    if (not isinstance(details, dict)
                        or len(details.keys()) != 1):
                        raise AttributeError("Incorrect parameters structure.")
                    params.append({
                        "name":param_name,
                        "type": details.get("type")
                    })
            except (ValueError, AttributeError) as e:
                raise ValueError(f"Incorrect function parameter value: {e}.")
            
        return param_input

    @field_validator("returns", mode="before")
    @classmethod
    def parse_return_type(cls, returns_input: Any) -> Any:
        """Converts an 'x,y' string into an integer tuple before validation.

        Args:
            returns_input (Any): Raw input from the config file (string or tuple).

        Returns:
            Any: string of returned type.

        Raises:
            ValueError: .
        """
        if isinstance(returns_input, dict):
            try:
                if len(returns_input.keys()) != 1:
                    raise AttributeError("")

                return returns_input.get("type")
            except (ValueError, AttributeError) as e:
                raise ValueError(f"Returned type not recognized: {e}.")

        return returns_input


class UserPrompt(BaseModel):
    prompt: str = Field(..., description="Content of user prompt")


class Output(BaseModel):
    prompt: str = Field()
    name: str = Field()
    parameters: list[Parameter] = Field()

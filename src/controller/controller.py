import sys

from json import JSONDecodeError
from pydantic import ValidationError

from src.service import InputHandler, OutputHandler
from src.model import FunctionDefinition, UserPrompt, Parameter, Output

def run_app(func_def: str, input: str, output: str) -> int:
    """Run the maze TUI application and report configuration errors.

    File reading, encoding and configuration syntax errors are displayed
    to the user and cause the application to return 1.

    Args:
        func_def: name of the file with function definitions.
        input: name of the file of input prompts.
        output: name of the file of the output.

    Returns:
        1 if ends with error, otherwise 0
    """
    input_handler = InputHandler()

    try:
        func_def_data: list[dict[str, str | dict[str, str | dict[str, str]]]] = input_handler.get_data(func_def)
        user_prompt_data: list[dict[str, str | dict[str, str | dict[str, str]]]] = input_handler.get_data(input)
    except (OSError, UnicodeError, ValueError, JSONDecodeError) as e:
        print(f"{e}", file=sys.stderr,)
        return 1

    tools = []
    prompts = []

    try:
        for tool in func_def_data:
            tools.append(FunctionDefinition.model_validate(tool))

        for prompt in user_prompt_data:
            prompts.append(UserPrompt.model_validate(prompt))
    except ValidationError as e:
        print("Config Validation Error(s):")
        for error in e.errors():
            field = f"{error['loc'][0]}: " if error['loc'] else ""
            print(f"  - {field}{error['msg']}", file=sys.stderr,)
        return 1

    output_data: list[Output] = []

    output_handler = OutputHandler()
    try:
        output_handler.save_output(output, output_data)
    except OSError as e:
        print(f"Error while saving the llm output: {e}", file=sys.stderr,)
        return 1
    except TypeError as e:
        print(f"Error while serializing the output object: {e}", file=sys.stderr,)
        return 1

    return 0
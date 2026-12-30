import sys
import json

from json import JSONDecodeError
from pydantic import ValidationError

from llm_sdk import Small_LLM_Model

from src.service import InputHandler, OutputHandler
from src.model import FunctionDefinition, UserPrompt, Parameter, Output


def create_function_selection_system_prompt(
        prompt: str,
        tools: list[FunctionDefinition]
    ) -> str:
    """
    
    """
    content = {
        "request": prompt,
        "tools": [
            {"name": tool.name, "description": tool.description}
            for tool in tools
        ]
    }

    content_json = json.dumps(content)

    return (
        "Choose the most suitable tool for the request."
        "Return only the exact name of the chosen tool."
        f"Information on tools: {content_json}"
    )


def run_controller(func_def: str, input: str, output: str) -> int:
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
        print(f"{e}", file=sys.stderr)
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


    prompt_text = create_function_selection_system_prompt(
        prompts[0].prompt, tools
    )
    model = Small_LLM_Model()
    token_ids = model.encode(prompt_text)[0].tolist()
    print(token_ids[:10])

    output_data: list[Output] = []

    # test output data
    tools[0].parameters[0].set_value(3)
    tools[0].parameters[1].set_value(2)
    out_example = Output.model_validate({
        "prompt": prompts[0].prompt,
        "name": tools[0].name,
        "parameters": {
            tools[0].parameters[0].name : tools[0].parameters[0].value,
            tools[0].parameters[1].name : tools[0].parameters[1].value
        }
    })

    output_data.append(out_example)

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
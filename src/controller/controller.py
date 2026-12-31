import sys
import json

from json import JSONDecodeError
from pydantic import ValidationError

from llm_sdk import Small_LLM_Model

from src.service import InputHandler, OutputHandler
from src.model import FunctionDefinition, UserPrompt, Parameter, Output


def _create_function_selection_prompt(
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


def _get_function_definition(
        tool_name: str,
        tools: list[FunctionDefinition]
    ) -> FunctionDefinition:
    for tool in tools:
        if tool.name == tool_name:
            return tool

    raise ValueError("Function of given was not provided.")


def _create_parameter_extraction_prompt(
        prompt: str,
        tool_description: str,
        params: list[Parameter],
        param: Parameter
    ) -> str:
    """
    
    """
    content = {
        "request": prompt,
        "chosen_tool": {
            "description": tool_description,
            "already extracted parameters": {
                p.name : p.value for p in params if p.value is not None
            },
            "current parameter to be extracted": {param.name : param.type}
        }
    }

    content_json = json.dumps(content)

    return (
        "Extract the next parameter from the request."
        "Return only the parameter value of the required data type."
        f"{content_json}"
    )

def get_allowed_tokens(
        encoded_tools: list[list[int]],
        generated_ids: list[int]
    ) -> set[int]:
    allowed_tokens: list[int] = []
    curr_idx: int = len(generated_ids)
    allowed_tokens = [
        tool[curr_idx] 
        for tool in encoded_tools
        if len(tool) > curr_idx and generated_ids == tool[:curr_idx]
    ]

    return set(allowed_tokens)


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
        print(e, file=sys.stderr)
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
            print(f"  - {field}{error['msg']}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1

    model = Small_LLM_Model()
    for tool in tools:
        ids = model.encode(tool.name)[0].tolist()
        print(tool.name, ids)
        print([model.decode([i]) for i in ids])
    output_data: list[Output] = []

    encoded_tools = [
        model.encode(tool.name)[0].tolist()
        for tool in tools
    ]

    generated_ids: list[int] = []

    # try:
    #     for prompt in prompts:
    #         prompt_text = _create_function_selection_prompt(
    #             prompt.prompt, tools
    #         )
    #         token_ids = model.encode(prompt_text)[0].tolist()

    #         chosen_tool_name = "..."
    #         chosen_tool: FunctionDefinition = _get_function_definition(
    #             chosen_tool_name, tools
    #         )

    #         tool_params: list[Parameter] = chosen_tool.parameters.deepcopy()
    #         for param in tool_params:
    #             prompt_text: str = _create_parameter_extraction_prompt(
    #                 prompt.prompt, chosen_tool.description,
    #                 extracted_params, param
    #             )

    #             token_ids = model.encode(prompt_text)[0].tolist()
    #             extracted_value = ...
    #             param.set_value(extracted_value)

    #         output_call = Output.model_validate(
    #             "prompt": prompt.prompt,
    #             "name": chosen_tool.name,
    #             "parameters": {param.name: param.value for param in tool_params}
    #         )

    #         output_data.append(output_call)

    # except ValidationError as e:
    #     print("Config Validation Error(s):")
    #     for error in e.errors():
    #         field = f"{error['loc'][0]}: " if error['loc'] else ""
    #         print(f"  - {field}{error['msg']}", file=sys.stderr)
    #     return 1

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
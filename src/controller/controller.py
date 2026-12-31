import sys
import json

from json import JSONDecodeError
from pydantic import ValidationError

from src.service import InputHandler, OutputHandler, RawInputData
from src.model import FunctionDefinition, UserPrompt, Parameter, Output


def _create_function_selection_prompt(
    prompt: str,
    tools: list[FunctionDefinition]
) -> str:
    """Build a prompt for choosing a function.

    Args:
        prompt: User request.
        tools: Available functions.

    Returns:
        The prompt text for the model.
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
    """Find a function by name.

    Args:
        tool_name: Name to look up.
        tools: Available functions.

    Returns:
        The matching function definition.

    Raises:
        ValueError: If the name is missing from the list.
    """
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
    """Build a prompt for extracting one argument value.

    Args:
        prompt: User request.
        tool_description: Description of the chosen function.
        params: Parameters with any values already extracted.
        param: Parameter to extract next.

    Returns:
        The prompt text for the model.
    """
    content = {
        "request": prompt,
        "chosen_tool": {
            "description": tool_description,
            "already extracted parameters": {
                p.name: p.value for p in params if p.value is not None
            },
            "current parameter to be extracted": {param.name: param.type}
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
    """Find the next tokens that can continue a function name.

    Args:
        encoded_tools: Token IDs for each function name.
        generated_ids: Token IDs generated so far.

    Returns:
        The allowed next token IDs.
    """
    curr_idx: int = len(generated_ids)
    allowed_tokens: list[int] = [
        tool[curr_idx]
        for tool in encoded_tools
        if len(tool) > curr_idx and generated_ids == tool[:curr_idx]
    ]

    return set(allowed_tokens)


def run_controller(func_def: str, input: str, output: str) -> int:
    """Read the input files and write the function call results.

    Args:
        func_def: Path to the function definitions.
        input: Path to the user prompts.
        output: Path to the output file.

    Returns:
        0 on success or 1 for a handled error.
    """
    input_handler = InputHandler()

    try:
        func_def_data: RawInputData = input_handler.get_data(func_def)
        user_prompt_data: RawInputData = input_handler.get_data(input)
    except (OSError, UnicodeError, ValueError, JSONDecodeError) as e:
        print(e, file=sys.stderr)
        return 1

    tools: list[FunctionDefinition] = []
    prompts: list[UserPrompt] = []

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

    # model = Small_LLM_Model()
    # for tool in tools:
    #     ids = model.encode(tool.name)[0].tolist()
    #     print(tool.name, ids)
    #     print([model.decode([i]) for i in ids])
    output_data: list[Output] = []

    # encoded_tools = [
    #     model.encode(tool.name)[0].tolist()
    #     for tool in tools
    # ]

    # generated_ids: list[int] = []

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
    #             "parameters": {param.name: param.value
    #               for param in tool_params}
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
            tools[0].parameters[0].name: tools[0].parameters[0].value,
            tools[0].parameters[1].name: tools[0].parameters[1].value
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
        print(
            f"Error while serializing the output object: {e}",
            file=sys.stderr)
        return 1

    return 0

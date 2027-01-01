import sys
import json

from copy import deepcopy
from json import JSONDecodeError
from pathlib import Path
from string import digits
from pydantic import ValidationError

from llm_sdk import Small_LLM_Model as SLM

from src.service import InputHandler, OutputHandler, RawInputData
from src.model import FunctionDefinition, UserPrompt, Parameter, Output
from src.constants import NUMBER_VALUES, BOOL_VALUES, NULL_VALUE, INTEGER_VALUES


def _get_eos_token(model: SLM) -> str:
    """Read the EOS token from the model's tokenizer configuration.
    
    Args:
        model: specific SLM model used in the program
    
    Returns:
        String token value for a given model.
    """
    tokenizer_path = Path(model.get_path_to_tokenizer_file())
    config_path = tokenizer_path.with_name("tokenizer_config.json")
    config = InputHandler().get_config(config_path)

    token = config.get("eos_token")
    if isinstance(token, dict):
        token = token.get("content")
    if not isinstance(token, str) or not token:
        raise ValueError(f"Missing or invalid eos_token in {config_path}")
    return token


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
    functions = "\n".join(
        f"{tool.name}: {tool.description}" for tool in tools
    )
    return (
        "Choose the function that best matches the user request. "
        "Return only its exact name.\n"
        f"Available functions:\n{functions}\n"
        f"User request: {prompt}\n"
        "Function name: "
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
    signature = ", ".join(f"{p.name} ({p.type})" for p in params)
    position = params.index(param) + 1
    key = json.dumps(param.name)
    return (
        "Extract one argument from the request. Do not compute the result.\n"
        f"Function: {tool_description}\n"
        f"Parameters in order: {signature}\n"
        f"Request: {prompt}\n"
        f"Return only argument {position} ({param.name}) as a JSON object "
        f"with exactly one key, {key}.\n"
        f"{{{key}: "
    )



def get_allowed_tokens(
    encoded_tools: list[list[int]],
    generated_ids: list[int],
    eos_token_id: int
) -> set[int]:
    """Find the next tokens that can continue a function name.

    Args:
        encoded_tools: Token IDs for each function name.
        generated_ids: Token IDs generated so far.
        eos_token_id: Token id for end of sequence

    Returns:
        The allowed next token IDs.
    """
    curr_idx: int = len(generated_ids)
    allowed_tokens: list[int] = [
        tool[curr_idx]
        for tool in encoded_tools
        if len(tool) > curr_idx and generated_ids == tool[:curr_idx]
    ]

    if generated_ids in encoded_tools:
        allowed_tokens.append(eos_token_id)

    return set(allowed_tokens)


def _get_allowed_number_tokens(
    encoded_allowed_values: dict[str, int],
    generated_ids: list[int],
    stop_token_ids: set[int]
) -> set[int] | None:
    """Find the next tokens that can continue a number.

    Args:
        encoded_tools: Token IDs for each value.
        generated_ids: Token IDs generated so far.
        stop_token_ids: Tokens that can end a complete number.

    Returns:
        The allowed next token IDs.
    """
    zero = [encoded_allowed_values["0"]]
    minus_zero = [encoded_allowed_values["-"], *zero]

    if generated_ids in [zero, minus_zero]:
        allowed = {encoded_allowed_values["e"], *stop_token_ids}
        if "." in encoded_allowed_values:
            allowed.add(encoded_allowed_values["."])
        return allowed

    encoding_map = encoded_allowed_values.copy()
    last_id: int | None = None

    if len(generated_ids) == 0:
        encoding_map.pop(".", None)
        encoding_map.pop("e", None)
        encoding_map.pop("+", None)
    else:
        last_id = generated_ids[-1]
        if last_id in [
            encoded_allowed_values.get(char) for char in "-."]:
            encoding_map.pop("e", None)
            if last_id == encoded_allowed_values["-"]:
                encoding_map.pop(".", None)

        if last_id != encoded_allowed_values["e"]:
            encoding_map.pop("+", None)
            encoding_map.pop("-", None)

        for char in ".e":
            if encoded_allowed_values.get(char) in generated_ids:
                encoding_map.pop(char, None)
                if char == "e":
                    encoding_map.pop(".", None)

    allowed_tokens: set[int] = set(encoding_map.values())
    if (last_id in [encoded_allowed_values[d] for d in digits]):
        allowed_tokens.update(stop_token_ids)

    return allowed_tokens


def _get_allowed_bool_tokens(
    encoded_allowed_values: dict[str, int],
    generated_ids: list[int],
    eos_token_id: int
) -> set[int] | None:
    """Find the next tokens that can continue a bool.

    Args:
        encoded_tools: Token ids for each bool.
        generated_ids: Token ids generated so far.
        eos_token_id: Token id for end of sequence

    Returns:
        The allowed next token IDs.
    """
    if not generated_ids:
        return set(encoded_allowed_values.values()) 

    return {eos_token_id}


def mask_logits(logits: list[float], allowed_tokens: set[int]) -> list[float]:
    """ Change not allowed logits values to -inf
        to avoid choosing them by the model

    Args:
        logits:
        allowed_tokens:

    Returns:
        List of logits values
    """
    return [
        logit if idx in allowed_tokens else float('-inf')
        for idx, logit in enumerate(logits)
    ]


def _get_allowed_values(param_type: str) -> list[str] | None:
    allowed_values = {
        "number": list(NUMBER_VALUES),
        "boolean": BOOL_VALUES,
        "null": NULL_VALUE,
        "integer": list(INTEGER_VALUES)
    }

    return allowed_values.get(param_type)


def _is_sequence_finished(generated_ids: list[int], eos_token_id: int) -> bool:
    """ Checks if the sequence of ids is a finished sequence.

    Args:
        generated_ids:
        eos_token_id: Token id for end of sequence

    Returns:
        True whether the last id in the sequence is the end of sequence
            else False
    """
    return bool(generated_ids) and generated_ids[-1] == eos_token_id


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

    model = SLM()
    eos_token = _get_eos_token(model)
    eos_token_id = model.encode(eos_token)[0].tolist()[0]
    (closing_brace_id,) = model.encode("}")[0].tolist()
    number_stop_ids = {eos_token_id, closing_brace_id}

    # for tool in tools:
    #     ids = model.encode(tool.name)[0].tolist()
    #     print(tool.name, ids)
    #     print([model.decode([i]) for i in ids])


    encoded_tools = [
        model.encode(tool.name)[0].tolist()
        for tool in tools
    ]
    # vocab_path = model.get_path_to_vocab_file()

    # with open(vocab_path, encoding="utf-8") as file:
    #     vocab = json.load(file)

    # print(type(vocab))
    # print(len(vocab))
    # print(list(vocab.items())[:20])
    # id_to_token = {
    #     token_id: token
    #     for token, token_id in vocab.items()
    # }

    # for text in ['hello', ' hello', '\n', 'ą', '{"', '": ', ' true']:
    #     ids = model.encode(text)[0].tolist()
    #     for token_id in ids:
    #         print(
    #             token_id,
    #             repr(id_to_token[token_id]),
    #             repr(model.decode([token_id]))
    #         )

    output_data: list[Output] = []
    try:
        for prompt in prompts:
            prompt_text = _create_function_selection_prompt(
                prompt.prompt, tools
            )

            token_ids: list[int] = model.encode(prompt_text)[0].tolist()
            generated_ids: list[int] = []

            while not _is_sequence_finished(generated_ids, eos_token_id):
                allowed_tokens = get_allowed_tokens(
                    encoded_tools, generated_ids, eos_token_id)
                logits: list[float] = model.get_logits_from_input_ids(
                    token_ids + generated_ids)
                masked_logits: list[float] = mask_logits(logits, allowed_tokens)
                next_token_id: int = masked_logits.index(max(masked_logits))
                generated_ids.append(next_token_id)

            chosen_tool_name = model.decode(generated_ids)
            chosen_tool: FunctionDefinition = _get_function_definition(
                chosen_tool_name, tools
            )

            tool_params: list[Parameter] = deepcopy(chosen_tool.parameters)

            for param in tool_params:
                prompt_text: str = _create_parameter_extraction_prompt(
                    prompt.prompt, chosen_tool.description,
                    tool_params, param
                )
                generated_ids: list[int] = []
                token_ids: list[int] = model.encode(prompt_text)[0].tolist()
                allowed_values: list[int] = _get_allowed_values(param.type)
                encoded_tokens = [
                    model.encode(allowed_value)[0].tolist()[0]
                    for allowed_value in allowed_values
                ]
                allowed_encoded_values = dict(zip(allowed_values, encoded_tokens))
                while True:
                    allowed_tokens = _get_allowed_number_tokens(
                        allowed_encoded_values, generated_ids, number_stop_ids)
                    logits: list[float] = model.get_logits_from_input_ids(
                        token_ids + generated_ids)
                    masked_logits: list[float] = mask_logits(logits, allowed_tokens)
                    next_token_id: int = masked_logits.index(max(masked_logits))
                    if next_token_id in number_stop_ids:
                        break
                    generated_ids.append(next_token_id)

                extracted_value = model.decode(generated_ids)
                param.set_value(extracted_value)

            output_call = Output.model_validate({
                "prompt": prompt.prompt,
                "name": chosen_tool.name,
                "parameters": {
                    param.name: param.value
                    for param in tool_params
                }
            })

            output_data.append(output_call)

    except ValidationError as e:
        print("Validation Error(s):")
        for error in e.errors():
            field = f"{error['loc'][0]}: " if error['loc'] else ""
            print(f"  - {field}{error['msg']}", file=sys.stderr)
        return 1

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

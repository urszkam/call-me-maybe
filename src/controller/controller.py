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
    try:
        func_def_data: dict[str, str | str] = InputHandler.get_config_data(config_file)
        input_data:
    except (OSError, UnicodeError, ValueError) as e:
        cp.error(f"{e}")
        return 1

    try:
        generator = MazeGenerator(config_data)
    except ValidationError as e:
        cp.error("Config Validation Error(s):")
        for error in e.errors():
            field = f"{error['loc'][0]}: " if error['loc'] else ""
            cp.error(f"  - {field}{error['msg']}")
        return 1

    option: MenuOption | None = None
    error_msg = ""

    try:

    except OSError as e:
        cp.error(f"Error while saving the llm output: {e}")
        return 1
    except RuntimeError as e:
        cp.error(f"Error while generating maze: {e}")
        return 1

    cp.print("Bye bye!")

    return 0
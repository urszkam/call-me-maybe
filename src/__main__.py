import argparse
import signal
import sys

from src.controller import run_controller


def main() -> int:
    """Parse the system arguments and run the application.

    Returns:
        Application exit code, or 130 when interrupted with Ctrl+C.
    """
    parser = argparse.ArgumentParser(
        description=""
    )
    parser.add_argument(
        "--functions_definition",
        type=str,
        default="data/input/functions_definition.json",
        help="Path to function definition file."
    )
    parser.add_argument(
        "--input",
        type=str,
        default="data/input/function_calling_tests.json",
        help="Path to input file."
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/output/function_calls.json",
        help="Path to output file."
    )
    args = parser.parse_args()

    try:
        return run_controller(
            func_def=args.functions_definition,
            input=args.input,
            output=args.output
        )
    except KeyboardInterrupt:
        return 128 + signal.SIGINT


if __name__ == "__main__":
    sys.exit(main())

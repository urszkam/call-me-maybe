import os
import json

from pathlib import Path
from typing import TypeAlias, cast

from src.model import Output


RawInputData: TypeAlias = list[
    dict[str, str | dict[str, str | dict[str, str]]]
]


class InputHandler:
    """Read json file with input data."""

    def get_data(self, file_path: str | Path) -> RawInputData:
        """Reads json data.

        Args:
            file_path (Union[str, Path]): Path to the json file.

        Returns:
            List of dictionaries with function or prompt information.

        Raises:
            FileNotFoundError: If the specified file does not exist.
            OSError: If the file cannot be opened or read.
            UnicodeDecodeError: If the file is not valid UTF-8.
            json.JSONDecodeError: If the file is not a valid json.
        """
        return cast(RawInputData, self._read_json(file_path))

    def get_config(self, file_path: str | Path) -> dict[str, object]:
        """Read a configuration stored as a JSON object."""
        config = self._read_json(file_path)
        if not isinstance(config, dict):
            raise ValueError(f"Expected a JSON object in {file_path}")
        return config

    def _read_json(self, file_path: str | Path) -> object:
        """Load a UTF-8 encoded JSON file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Error: File '{path}' not found")

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)


class OutputHandler:
    def save_output(self, output_path: str, output_data: list[Output]) -> None:
        """Write output function calls to a json file.

        Args:
            ouput_path: path to the output json file.
            output_data: list of Output objects

        Raises:
            OSError: If the write operation cannot be completed.
            TypeError: If the output data is an incorrect json
        """
        dir = os.path.dirname(output_path)
        os.makedirs(dir, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                [item.model_dump(mode="json")for item in output_data],
                file,
                indent=2,
                ensure_ascii=False,
            )

import os
import json
from pathlib import Path

from src.model import Output

class InputHandler:
    """Read configuration key-value pairs from a text file."""

    def get_data(
            self, file_path: str | Path
        ) -> list[dict[str, str | dict[str, str | dict[str, str]]]]:
        """Reads config file with key-value pairs.

        Args:
            file_path (Union[str, Path]): Path to the configuration file.

        Returns:
            Dictionary with config variables names as keys and corresponding
            values.

        Raises:
            FileNotFoundError: If the specified config file does not exist.
            OSError: If the configuration file cannot be opened or read.
            UnicodeDecodeError: If the configuration file is not valid UTF-8.
            ValueError: If a non-empty, non-comment line has no '=' separator.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Error: File '{path}' not found")

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data


class OutputHandler:
    """Class responsible for saving the maze output to the file.

    """

    def save_output(self, output_path: str, output_data: list[Output]) -> None:
        """Write maze generator output data to a file

        Args:
            output_data: dictionary with maze hex bitmask,
                entry, exit and path

        Raises:
            OSError: when the write operation cannot be completed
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

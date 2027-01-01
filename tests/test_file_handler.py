import json

from pathlib import Path
import pytest

from typing import Any
from pydantic import ValidationError

from src.model import Output
from src.service import InputHandler, OutputHandler

def _write_functions_def_file(
    path: Path,
) -> Path:
    """Helper to write a config file for testing."""
    config_content =[
        {
            "name": "first name",
            "description": "First desc.",
            "parameters": {
            "a": {
                "type": "number"
            },
            "b": {
                "type": "number"
            }
            },
            "returns": {
                "type": "number"
            }
        },
        {
            "name": "second name",
            "description": "Second desc.",
            "parameters": {
            "name": {
                "type": "string"
            }
            },
            "returns": {
                "type": "string"
            }
        }
    ]

    config_path = path / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config_content))
    return config_path


def _write_prompts_file(
    path: Path,
) -> Path:
    """Helper to write a config file for testing."""
    config_content =[
        {
            "prompt": "What is the sum of 2 and 3?"
        },
        {
            "prompt": "What is the sum of 265 and 345?"
        },
        {
            "prompt": "Greet shrek"
        }
    ]

    config_path = path / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config_content))
    return config_path


def test_function_defs_input_handler(tmp_path: Path) -> None:
    """Test that two generators configured with the same seed generate
      identical maze walls."""
    path = _write_functions_def_file(tmp_path / "dir1")

    input_handler = InputHandler()
    functions = input_handler.get_data(path)

    assert type(functions) == list
    assert type(functions[0]) == dict
    assert len(functions) == 2
    assert "name" in functions[0]
    assert "description" in functions[0]
    assert "parameters" in functions[0]
    assert "returns" in functions[0]
    assert type(functions[0]["parameters"]) == dict
    assert type(functions[0]["returns"]) == dict
    assert type(functions[0]["name"]) == str


def test_prompts_input_handler(tmp_path: Path) -> None:
    """Test that two generators configured with the same seed generate
      identical maze walls."""
    path = _write_prompts_file(tmp_path / "dir1")

    input_handler = InputHandler()
    prompts = input_handler.get_data(path)

    assert type(prompts) == list
    assert type(prompts[0]) == dict
    assert len(prompts) == 3
    assert "prompt" in prompts[0]
    assert len(prompts[0]) == 1
    assert type(prompts[0]["prompt"]) == str


def test_input_handler_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "invalid.json"
    path.write_text("[", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        InputHandler().get_data(path)


def test_output_handler_saves_function_calls(tmp_path: Path) -> None:
    """Write function calls as indented JSON."""
    path = tmp_path / "function_calls.json"
    expected = {
        "prompt": "prompt here",
        "name": "function name",
        "parameters": {"a": "some value"},
    }

    OutputHandler().save_output(str(path), [Output.model_validate(expected)])

    content = path.read_text(encoding="utf-8")
    assert json.loads(content) == [expected]
    assert '"prompt here"' in content


def test_get_config(tmp_path: Path) -> None:
    path = tmp_path / "tokenizer_config.json"
    path.write_text('{"eos_token": "</s>"}', encoding="utf-8")
    assert InputHandler().get_config(path) == {"eos_token": "</s>"}


def test_get_config_rejects_list(tmp_path: Path) -> None:
    path = tmp_path / "tokenizer_config.json"
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="Expected a JSON object"):
        InputHandler().get_config(path)

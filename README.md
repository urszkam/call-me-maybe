*This project has been created as part of the 42 curriculum by urkamins.*

## Table of Contents
- [Description](#description)
    - [Overview](#overview)
    - [Bonus Features](#bonus-features)
- [Instructions](#instructions)
    - [Prerequisites](#prerequisites)
    - [Clone the Repository](#clone-the-repository)
    - [Config](#config)
    - [Usage](#usage)
    - [Linting](#linting)
    - [Cleanup](#cleanup)
- [Algorithm](#algorithm)
    - [Algorithm explanation](#algorithm-explanation)
    - [Design decisions](#design-decisions)
    - [Performance analysis](#performance-analysis)
- [Example Usage](#example-usage)
- [Challenges faced](#challenges-faced)
- [Testing strategy](#testing-strategy)
- [Resources](#resources)
    - [Documentation](#documentation)
    - [AI usage](#ai-usage)

## Description

### Overview

### Bonus Features
The project also includes the following additional features:


## Instructions
### Prerequisites
- Python 3.10 or newer
- uv installed.

### Clone the Repository
```bash
git clone git@github.com:urszkam/call-me-maybe.git
cd call-me-maybe
```

### Usage
Install the uv project manager and the project dependencies:

```bash
make install
```

This command runs *uv sync --locked*. It creates the virtual environment and installs dependencies
from *uv.lock* file, checking that it is consistent with *pyproject.toml*.

The application can then be started with:

```bash
make run
```

The command executes
```bash
uv run python3 -m src c [--functions_definition <function_definition_file>] [--input <input_file>] [--
output <output_file>
```
uv run uses the project's virtual environment automatically with default values of optional arguments:
    --functions_definition data/input/functions_definition.json
    --input data/input/function_calling_tests.json
    --output data/output/function_calls.json

### Config


### Linting
Run the following command to check code style and types:

```bash
make lint
```

For stricter checks, use:

```bash
make lint-strict
```

### Cleanup
Run the following command to remove Python temporary files:

```bash
make clean
```

It removes **.mypy_cache and __pycache__** directories.

## Algorithm
### Algorithm explanation

### Design decisions

### Performance analysis

## Example usage


## Challenges faced


## Testing strategy
```bash
tests/test_models.py::test_valid_parameter PASSED                                                     [  2%]
tests/test_models.py::test_valid_parameter_types[string] PASSED                                       [  4%]
tests/test_models.py::test_valid_parameter_types[number] PASSED                                       [  7%]
tests/test_models.py::test_valid_parameter_types[boolean0] PASSED                                     [  9%]
tests/test_models.py::test_valid_parameter_types[array] PASSED                                        [ 12%]
tests/test_models.py::test_valid_parameter_types[boolean1] PASSED                                     [ 14%]
tests/test_models.py::test_valid_parameter_types[object] PASSED                                       [ 17%]
tests/test_models.py::test_invalid_parameter_types[str] PASSED                                        [ 19%]
tests/test_models.py::test_invalid_parameter_types[float] PASSED                                      [ 21%]
tests/test_models.py::test_invalid_parameter_types[dictionary] PASSED                                 [ 24%]
tests/test_models.py::test_invalid_parameter_missing_name PASSED                                      [ 26%]
tests/test_models.py::test_invalid_parameter_missing_type PASSED                                      [ 29%]
tests/test_models.py::test_valid_parameter_values[string-example] PASSED                              [ 31%]
tests/test_models.py::test_valid_parameter_values[number-6.66] PASSED                                 [ 34%]
tests/test_models.py::test_valid_parameter_values[boolean-False] PASSED                               [ 36%]
tests/test_models.py::test_valid_parameter_values[array-value3] PASSED                                [ 39%]
tests/test_models.py::test_valid_parameter_values[object-value4] PASSED                               [ 41%]
tests/test_models.py::test_invalid_parameter_values[string-10] PASSED                                 [ 43%]
tests/test_models.py::test_invalid_parameter_values[number-string] PASSED                             [ 46%]
tests/test_models.py::test_invalid_parameter_values[object-value2] PASSED                             [ 48%]
tests/test_models.py::test_valid_prompt PASSED                                                        [ 51%]
tests/test_models.py::test_valid_function_definition PASSED                                           [ 53%]
tests/test_models.py::test_valid_function_definition_return[string] PASSED                            [ 56%]
tests/test_models.py::test_valid_function_definition_return[number] PASSED                            [ 58%]
tests/test_models.py::test_valid_function_definition_return[boolean0] PASSED                          [ 60%]
tests/test_models.py::test_valid_function_definition_return[array] PASSED                             [ 63%]
tests/test_models.py::test_valid_function_definition_return[boolean1] PASSED                          [ 65%]
tests/test_models.py::test_valid_function_definition_return[object] PASSED                            [ 68%]
tests/test_models.py::test_invalid_function_definition_return[str0] PASSED                            [ 70%]
tests/test_models.py::test_invalid_function_definition_return[float] PASSED                           [ 73%]
tests/test_models.py::test_invalid_function_definition_return[dictionary] PASSED                      [ 75%]
tests/test_models.py::test_invalid_function_definition_return[str1] PASSED                            [ 78%]
tests/test_models.py::test_invalid_function_definition_param_schema[parameters0] PASSED               [ 80%]
tests/test_models.py::test_invalid_function_definition_param_schema[parameters1] PASSED               [ 82%]
tests/test_models.py::test_invalid_function_definition_param_schema[parameters2] PASSED               [ 85%]
tests/test_models.py::test_invalid_function_definition_param_schema[parameters3] PASSED               [ 87%]
tests/test_models.py::test_invalid_function_definition_schema[schema0] PASSED                         [ 90%]
tests/test_models.py::test_invalid_function_definition_schema[schema1] PASSED                         [ 92%]
tests/test_models.py::test_invalid_function_definition_schema[schema2] PASSED                         [ 95%]
tests/test_models.py::test_invalid_function_definition_schema[schema3] PASSED                         [ 97%]
tests/test_models.py::test_invalid_function_definition_extra_value PASSED                             [100%]

============================================ 41 passed in 0.19s ============================================
```

## Resources
### Documentation:
- [JSON library](https://docs.python.org/3/library/json.html)
- [Argument parser](https://docs.python.org/3/library/argparse.html)
- [Pytest](https://docs.pytest.org/en/stable/contents.html)
- []()
- []()
- []()
- []()

### AI usage:
- 



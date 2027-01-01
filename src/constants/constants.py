from types import UnionType
from string import digits


TYPE_MAPPING = {
    "string": str,
    "number": int | float,
    "integer": int,
    "boolean": bool,
    "array": list,
    "object": dict,
    "null": type(None)
}

NUMBER_VALUES = digits + ".+-e"

INTEGER_VALUES = digits + "+-e"

BOOL_VALUES = ["true", "false"]

NULL_VALUE = ["null"]

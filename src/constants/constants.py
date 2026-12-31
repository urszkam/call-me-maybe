TYPE_MAPPING: dict[str, type[object] | tuple[type[object], ...]] = {
    "string": str,
    "number": (int, float),
    "integer": int,
    "boolean": bool,
    "array": list,
    "object": dict,
    "null": type(None)
}

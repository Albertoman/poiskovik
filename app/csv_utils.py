import ast


def parse_rubrics(raw_value: str) -> list[str]:
    try:
        value = ast.literal_eval(raw_value)
    except (ValueError, SyntaxError):
        return []

    if not isinstance(value, list):
        return []

    return [str(item) for item in value]

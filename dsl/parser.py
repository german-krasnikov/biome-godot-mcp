"""Simple line-oriented parser for the SURFACE tools .biome format.

Handles: SURFACE / TOOL / LEVEL / ARG / END / # comments.
Default values: bare tokens (3, True, None) or single-quoted strings ('res://').
"""
import ast
from pathlib import Path

_NO_DEFAULT = object()  # sentinel: arg has no default value


def parse_biome(filepath: Path | str) -> list[dict]:
    """Parse a .biome file; return list of tool dicts."""
    tools: list[dict] = []
    current: dict | None = None

    for raw in Path(filepath).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("SURFACE"):
            continue

        if line.startswith("TOOL "):
            current = _parse_tool_line(line)
            tools.append(current)

        elif line.startswith("LEVEL ") and current is not None:
            token = line.split(None, 1)[1].strip()
            current["level"] = "ALWAYS" if token == "ALWAYS" else int(token)

        elif line.startswith("ARG ") and current is not None:
            arg = _parse_arg_line(line)
            if arg:
                current["args"].append(arg)

        elif line == "END":
            current = None

    return tools


def _parse_tool_line(line: str) -> dict:
    """Parse: TOOL name CATEGORY EFFECT "summary" """
    q_close = line.rfind('"')
    q_open = line.rfind('"', 0, q_close)
    summary = line[q_open + 1:q_close]
    tokens = line[:q_open].split()
    return {
        "name": tokens[1],
        "category": tokens[2],
        "effect": tokens[3],
        "summary": summary,
        "args": [],
        "level": None,
    }


def _parse_arg_line(line: str) -> dict | None:
    """Parse: ARG name type [DEFAULT value|'value'] "description" """
    # Description = text between the LAST pair of double-quotes
    q_close = line.rfind('"')
    q_open = line.rfind('"', 0, q_close)
    if q_open < 0:
        return None
    desc = line[q_open + 1:q_close]
    rest = line[:q_open].strip()

    tokens = rest.split()
    if len(tokens) < 3:
        return None

    name = tokens[1]
    type_ = tokens[2]
    default = _NO_DEFAULT

    if len(tokens) > 3 and tokens[3] == "DEFAULT":
        default = _parse_default(" ".join(tokens[4:]))

    return {
        "name": name,
        "type": type_,
        "default": default,
        "description": desc,
        "required": default is _NO_DEFAULT,
    }


def _parse_default(raw: str):
    """Parse a DEFAULT value token or single-quoted string."""
    raw = raw.strip()
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]  # strip single quotes → Python string
    if raw == "None":
        return None
    if raw == "True":
        return True
    if raw == "False":
        return False
    try:
        return ast.literal_eval(raw)
    except (ValueError, SyntaxError):
        return raw

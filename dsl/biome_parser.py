"""Simple line-oriented parser for the SURFACE tools .biome format.

Handles: SURFACE / TOOL / FORWARD / HANDLER / MODULE / FUNC / CMD / LEVEL / ARG / END / # comments.
Default values: bare tokens (3, True, None) or single-quoted strings ('res://').
ARG supports optional AS <internal_name> for kwarg remapping.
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

        elif line == "FORWARD" and current is not None:
            current["forward"] = True

        elif line.startswith("HANDLER ") and current is not None:
            current["handler"] = line.split(None, 1)[1].strip()

        elif line.startswith("MODULE ") and current is not None:
            current["module"] = line.split(None, 1)[1].strip()

        elif line.startswith("FUNC ") and current is not None:
            current["func"] = line.split(None, 1)[1].strip()

        elif line.startswith("CMD ") and current is not None:
            current["cmd"] = line.split(None, 1)[1].strip()

        elif line.startswith("LEVEL ") and current is not None:
            token = line.split(None, 1)[1].strip()
            current["level"] = "ALWAYS" if token == "ALWAYS" else int(token)

        elif line.startswith("TAG ") and current is not None:
            current["tags"].append(line.split(None, 1)[1].strip())

        elif line.startswith("BLAST ") and current is not None:
            current["blast"] = int(line.split(None, 1)[1].strip())

        elif line.startswith("EXPECT ") and current is not None:
            raw = line.split(None, 1)[1].strip()
            current["expect"] = raw.strip('"')

        elif line.startswith("READ ") and current is not None:
            current["reads"].extend(line.split(None, 1)[1].strip().split())

        elif line.startswith("ACTION ") and current is not None:
            current["actions"] = line.split(None, 1)[1].strip().split()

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
        "forward": False,
        "handler": None,
        "module": None,
        "func": None,
        "cmd": None,
        "tags": [],
        "blast": None,
        "expect": None,
        "reads": [],
        "actions": [],
    }


def _parse_arg_line(line: str) -> dict | None:
    """Parse: ARG name type [AS internal] [DEFAULT value|'value'] "description" """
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
    internal_name = None
    default = _NO_DEFAULT

    idx = 3
    if idx < len(tokens) and tokens[idx] == "AS":
        idx += 1
        if idx < len(tokens):
            internal_name = tokens[idx]
            idx += 1

    if idx < len(tokens) and tokens[idx] == "DEFAULT":
        default = _parse_default(" ".join(tokens[idx + 1:]))

    return {
        "name": name,
        "type": type_,
        "internal_name": internal_name,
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


def parse_protocol(filepath: Path | str) -> list[dict]:
    """Parse a SURFACE protocol .biome file; return list of CONST dicts.

    Each dict: {"name": str, "value": int|float|str, "type": "int"|"float"|"str"}
    """
    consts: list[dict] = []
    for raw in Path(filepath).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("SURFACE") or line == "END":
            continue
        if line.startswith("CONST "):
            parts = line.split(None, 2)
            if len(parts) < 3:
                continue
            name, raw_val = parts[1], parts[2]
            value, type_ = _parse_const_value(raw_val)
            consts.append({"name": name, "value": value, "type": type_})
    return consts


def _parse_const_value(raw: str) -> tuple:
    """Parse a CONST value; return (value, type_str)."""
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"'):
        return raw[1:-1], "str"
    if "." in raw:
        try:
            return float(raw), "float"
        except ValueError:
            pass
    try:
        return int(raw), "int"
    except ValueError:
        return raw, "str"


def _dict_to_tool_schema(d: dict):
    """Convert a parse_biome dict to a ToolSchema instance."""
    from biome_editor.tool_schema import ArgSchema, ToolEffect, ToolSchema  # noqa: F811

    effect = ToolEffect(d["effect"]) if d["effect"] else ToolEffect.RO
    args = [_dict_to_arg_schema(a) for a in d["args"]]
    return ToolSchema(
        name=d["name"],
        category=d["category"],
        effect=effect,
        summary=d["summary"],
        args=args,
        forward=d.get("forward", False),
        handler=d.get("handler") or "",
        module=d.get("module") or "",
        func=d.get("func") or "",
        cmd=d.get("cmd") or "",
        level=d.get("level") if d.get("level") is not None else 5,
        tags=d.get("tags") or [],
        blast=d.get("blast"),
        expect=d.get("expect"),
        reads=d.get("reads") or [],
        actions=d.get("actions") or [],
    )


def _dict_to_arg_schema(a: dict):
    """Convert an arg dict to an ArgSchema instance."""
    from biome_editor.tool_schema import ArgSchema

    if a.get("required"):
        default_str = None
    else:
        raw = a["default"]
        default_str = None if raw is None else str(raw)
    return ArgSchema(
        name=a["name"],
        type=a["type"],
        default=default_str,
        description=a.get("description", ""),
        internal_name=a.get("internal_name"),
    )


def parse_tools_typed(filepath: Path | str) -> list:
    """Parse a .biome file; return list of ToolSchema instances."""
    return [_dict_to_tool_schema(d) for d in parse_biome(filepath)]


def parse_settings(filepath: Path | str) -> dict:
    """Parse a SURFACE settings .biome file.

    Returns dict with keys: settings, presets, states, substates.
    """
    settings: list[dict] = []
    presets: list[dict] = []
    states: list[dict] = []
    substates: list[dict] = []

    for raw in Path(filepath).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("SURFACE") or line == "END":
            continue

        if line.startswith("SETTING "):
            settings.append(_parse_setting_line(line))
        elif line.startswith("PRESET "):
            presets.append(_parse_preset_line(line))
        elif line.startswith("STATE "):
            states.append(_parse_state_line(line))
        elif line.startswith("SUBSTATE "):
            substates.append(_parse_state_line(line, prefix="SUBSTATE"))

    return {"settings": settings, "presets": presets, "states": states, "substates": substates}


def _parse_setting_line(line: str) -> dict:
    """Parse: SETTING name type default "desc" [MIN n] [MAX n] [VALUES a,b,c]"""
    q_close = line.rfind('"')
    q_open = line.rfind('"', 0, q_close)
    desc = line[q_open + 1:q_close]
    before = line[:q_open].strip()
    after = line[q_close + 1:].strip()

    tokens = before.split()
    name, type_, default = tokens[1], tokens[2], tokens[3]

    result: dict = {"name": name, "type": type_, "default": default, "description": desc}

    tail_tokens = after.split() if after else []
    i = 0
    while i < len(tail_tokens):
        if tail_tokens[i] == "MIN" and i + 1 < len(tail_tokens):
            result["min"] = int(tail_tokens[i + 1])
            i += 2
        elif tail_tokens[i] == "MAX" and i + 1 < len(tail_tokens):
            result["max"] = int(tail_tokens[i + 1])
            i += 2
        elif tail_tokens[i] == "VALUES" and i + 1 < len(tail_tokens):
            result["values"] = tail_tokens[i + 1].split(",")
            i += 2
        else:
            i += 1

    return result


def _parse_preset_line(line: str) -> dict:
    """Parse: PRESET name "description" """
    q_close = line.rfind('"')
    q_open = line.rfind('"', 0, q_close)
    desc = line[q_open + 1:q_close]
    tokens = line[:q_open].split()
    return {"name": tokens[1], "description": desc}


def _parse_state_line(line: str, prefix: str = "STATE") -> dict:
    """Parse: STATE/SUBSTATE name "label" "sub" "pill" """
    parts = line.split('"')
    name = parts[0].split()[1]
    label = parts[1] if len(parts) > 1 else ""
    sub = parts[3] if len(parts) > 3 else ""
    pill = parts[5] if len(parts) > 5 else ""
    return {"name": name, "label": label, "sub": sub, "pill": pill}

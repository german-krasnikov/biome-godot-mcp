"""Shared compiler-backed TOOL reader and project-specific protocol and settings readers."""

import importlib.util
import os
import subprocess
from pathlib import Path

_DSL = Path(__file__).resolve().parent
_NO_DEFAULT = object()


def _require_checkout(path: Path, expected: str) -> None:
    try:
        actual = subprocess.check_output(
            ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
        ).strip()
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"No checkout at {path}, expected revision {expected}") from exc
    if actual != expected:
        raise RuntimeError(f"Checkout at {path} is {actual}, expected {expected}")


def _core_codegen():
    manifest = (_DSL / "biome.project").read_text(encoding="utf-8").splitlines()
    _, _, constructs, _, core_pin = next(
        line.split() for line in manifest if line.startswith("CONSTRUCTS EXT ")
    )
    core_dsl = (_DSL / constructs).resolve().parent
    _require_checkout(core_dsl, core_pin)
    reader = importlib.util.spec_from_file_location("product_codegen", core_dsl / "product_codegen.py")
    if reader is None or reader.loader is None:
        raise RuntimeError(f"Cannot load the core TOOL reader from {core_dsl}")
    module = importlib.util.module_from_spec(reader)
    reader.loader.exec_module(module)
    return module



def parse_biome(filepath: Path | str) -> list[dict]:
    """Read TOOL and its arguments through the pinned core DSL reader."""
    manifest = (_DSL / "biome.project").read_text(encoding="utf-8").splitlines()
    compiler_pin = next(line.split()[1] for line in manifest if line.startswith("TOOLCHAIN "))
    toolchain = Path(os.environ.get("BIOME_DSL_ROOT", _DSL.parent.parent / "biome-dsl"))
    cli = Path(os.environ.get(
        "BIOME_CLI", toolchain / "implementations/typescript/packages/biome/src/bin.mjs"
    )).resolve()
    if not (cli.parent / "support" / "render-surface.mjs").is_file():
        raise RuntimeError(f"Expected the Biome DSL checkout CLI at {cli}; set BIOME_DSL_ROOT")
    _require_checkout(cli.parent, compiler_pin)

    return _core_codegen().read_tool_catalog(filepath, _NO_DEFAULT)


def retired_public_names() -> dict[str, str]:
    return _core_codegen().retired_public_names("godot")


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
    from biome_editor.tool_schema import ToolEffect, ToolSchema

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

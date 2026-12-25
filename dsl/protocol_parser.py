"""Strict native grammar for the wire constant table."""

import json
import math
import re
from pathlib import Path

CS_PROTOCOL_CLASS = "ProtocolConstants"

_CONST = re.compile(r"CONST[ \t]+([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*)[ \t]+(.+)")
_INT = re.compile(r"[+-]?[0-9]+")
_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def cs_constant_name(name: str) -> str:
    return "".join(word.capitalize() for word in name.split("_"))


def _value(raw: str) -> tuple[int | float | str, str]:
    if raw.startswith('"'):
        value = json.loads(raw)
        return value, "str"
    if _INT.fullmatch(raw):
        value = int(raw)
        if not -(2**31) <= value < 2**31:
            raise ValueError("integer constant falls outside the C# int range")
        return value, "int"
    if _NUMBER.fullmatch(raw):
        value = float(raw)
        if not math.isfinite(value):
            raise ValueError("floating-point constant must be finite")
        return value, "float"
    raise ValueError("expected an integer, finite double, or JSON string")


def parse_protocol(filepath: Path | str) -> list[dict]:
    """Read one closed SURFACE protocol with typed, uniquely named CONST rows."""
    path = Path(filepath)
    consts = []
    symbols = {CS_PROTOCOL_CLASS}
    started = closed = False
    lines = path.read_text(encoding="utf-8").split("\n")
    for number, line in enumerate(lines, start=1):
        line = line.strip(" \t")
        if not line or line.startswith("#"):
            continue
        try:
            if not started:
                if line.split() != ["SURFACE", "protocol"]:
                    raise ValueError("expected SURFACE protocol")
                started = True
                continue
            if closed:
                raise ValueError("unexpected content after END")
            if line == "END":
                closed = True
                continue
            match = _CONST.fullmatch(line)
            if not match:
                raise ValueError("expected CONST NAME value or END")
            name, literal = match.groups()
            symbol = cs_constant_name(name)
            if symbol in symbols:
                raise ValueError(f"duplicate constant or reserved C# symbol: {name}")
            value, type_ = _value(literal)
            consts.append({"name": name, "value": value, "type": type_})
            symbols.add(symbol)
        except ValueError as exc:
            raise ValueError(f"{path}:{number}: {exc}") from exc
    if not closed:
        raise ValueError(f"{path}:{len(lines)}: missing END for SURFACE protocol")
    return consts

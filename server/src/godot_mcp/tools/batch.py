"""Check public operations at the batch boundary and translate them to private Godot commands."""

import json

from fastmcp.exceptions import ToolError
from pydantic import TypeAdapter, ValidationError

from ._generated_catalog import NATIVE_COMMANDS, TOOL_CATALOG
from .console import mark_timestamp

_bridge = None

_TYPES = {"str": str, "int": int, "float": float, "bool": bool, "list": list, "dict": dict}
# Catalog arguments that the add-on reads under another key.
_WIRE_KEYS = {
    "create_node": {"node_type": "type"},
    "create_resource": {"resource_type": "type"},
    "list_assets": {"ext": "filter"},
    "run_tests": {"name_filter": "filter"},
    "run_tests_wait": {"name_filter": "filter"},
    "set_material_property": {"prop": "property"},
}


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


def _wire_arguments(name: str, given: dict) -> dict:
    """Return the arguments as the add-on reads them. Refuse what a direct call refuses."""
    renamed = _WIRE_KEYS.get(name, {})
    for key, wire_key in renamed.items():
        # Batches used to take the add-on's key.
        if wire_key in given and key not in given:
            given[key] = given.pop(wire_key)
    arguments = TOOL_CATALOG[name]["args"]
    unknown = given.keys() - {argument["name"] for argument in arguments}
    if unknown:
        raise ToolError(f"Unknown argument for {name}: {', '.join(sorted(unknown))}")

    wire = {}
    for argument in arguments:
        key, value = argument["name"], argument["default"]
        if key in given:
            try:
                value = TypeAdapter(_TYPES[argument["type"]]).validate_python(given[key])
            except ValidationError as error:
                raise ToolError(f"Argument {key} of {name} must be of type {argument['type']}") from error
        elif argument["required"]:
            raise ToolError(f"Missing argument for {name}: {key}")
        elif value is None or value == "":
            continue
        wire[renamed.get(key, key)] = value
    return wire


def _native_op(op):
    name = op.get("cmd") if isinstance(op, dict) else op
    native = NATIVE_COMMANDS.get(name) if isinstance(name, str) else None
    if native is None:
        return {"_public_rejection": f"Unknown batch tool: {name!s}"}
    row = op if isinstance(op, dict) else {}
    # A nested object owns all arguments. Values beside it are not sent.
    nested = isinstance(row.get("args"), dict)
    given = dict(row["args"]) if nested else {key: value for key, value in row.items() if key not in {"cmd", "id"}}
    try:
        arguments = _wire_arguments(name, given)
        if name == "execute_batch":
            arguments["ops"] = [_native_op(child) for child in arguments["ops"]]
        elif name == "execute_batch_atomic":
            arguments["ops"] = _atomic_ops(arguments["ops"])
        elif name == "get_console_logs_since":
            arguments["since"] = mark_timestamp(arguments.pop("mark_id"))
    except (ValueError, ToolError) as error:
        return {"_public_rejection": str(error)}
    return {"cmd": native, "args": arguments} if nested else {"cmd": native, **arguments}


def batch_payload(ops: list) -> dict:
    return {"ops": [_native_op(op) for op in ops]}


async def batch(ops: list[str | dict]) -> str:
    """Execute multiple public commands in order, continuing after a rejected row."""
    result = await _bridge.send("batch", batch_payload(ops))
    n = len(ops)
    return f"{result.get('data', '')}\nbatch: {n} cmds, {max(0, n - 1)} rtt saved"


def _atomic_ops(ops: str) -> str:
    if not isinstance(ops, str):
        raise ToolError("Atomic batch expects public command names")
    if not ops.strip():
        return ""
    try:
        names = json.loads(ops) if ops.lstrip().startswith("[") else [name.strip() for name in ops.split(",")]
    except json.JSONDecodeError as error:
        raise ToolError("Invalid atomic batch JSON") from error
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise ToolError("Atomic batch expects public command names")
    native = []
    for name in names:
        if name not in NATIVE_COMMANDS:
            raise ToolError(f"Unknown batch tool: {name}")
        if any(argument["required"] for argument in TOOL_CATALOG[name]["args"]):
            raise ToolError(f"{name} needs arguments. An atomic batch sends only names; use execute_batch")
        native.append(NATIVE_COMMANDS[name])
    return ",".join(native)


async def batch_execute_atomic(ops: str) -> str:
    """Resolve all public names before invoking the native undo transaction."""
    result = await _bridge.send("batch_execute_atomic", {"ops": _atomic_ops(ops)})
    return result.get("data", "")

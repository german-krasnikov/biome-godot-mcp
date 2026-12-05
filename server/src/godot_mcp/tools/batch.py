"""Map public operation names to private Godot commands at the batch boundary."""

import json

from fastmcp.exceptions import ToolError

from ._generated_catalog import NATIVE_COMMANDS
from .console import mark_timestamp

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


def _native_op(op):
    name = op.get("cmd") if isinstance(op, dict) else op
    native = NATIVE_COMMANDS.get(name) if isinstance(name, str) else None
    if native is None:
        return {"_public_rejection": f"Unknown batch tool: {name!s}"}
    native_op = {
        **({key: value for key, value in op.items() if key != "_public_rejection"} if isinstance(op, dict) else {}),
        "cmd": native,
    }
    if name == "get_console_logs_since":
        nested = isinstance(native_op.get("args"), dict)
        arguments = dict(native_op["args"]) if nested else native_op
        try:
            arguments["since"] = mark_timestamp(arguments.pop("mark_id", None))
        except ValueError as error:
            return {"_public_rejection": str(error)}
        if nested:
            native_op["args"] = arguments
    return native_op


def batch_payload(ops: list) -> dict:
    return {"ops": [_native_op(op) for op in ops]}


async def batch(ops: list[str | dict]) -> str:
    """Execute multiple public commands in order, continuing after a rejected row."""
    result = await _bridge.send("batch", batch_payload(ops))
    n = len(ops)
    return f"{result.get('data', '')}\nbatch: {n} cmds, {max(0, n - 1)} rtt saved"


async def batch_execute_atomic(ops: str) -> str:
    """Resolve all public names before invoking the native undo transaction."""
    try:
        names = json.loads(ops) if ops.lstrip().startswith("[") else [name.strip() for name in ops.split(",")]
    except json.JSONDecodeError as error:
        raise ToolError("Invalid atomic batch JSON") from error
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise ToolError("Atomic batch expects public command names")
    if ops.strip() == "":
        names = []
    native = []
    for name in names:
        if name not in NATIVE_COMMANDS:
            raise ToolError(f"Unknown batch tool: {name}")
        native.append(NATIVE_COMMANDS[name])
    result = await _bridge.send("batch_execute_atomic", {"ops": ",".join(native)})
    return result.get("data", "")

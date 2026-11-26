"""Script file tools: read_script, write_script, attach_script."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def read_script(path: str) -> str:
    """Read the contents of a GDScript or C# file."""
    result = await _bridge.send("read_script", {"path": path})
    return result.get("data", "")


async def write_script(path: str, content: str) -> str:
    """Write/create a script file. Path must start with res://."""
    result = await _bridge.send("write_script", {"path": path, "content": content})
    return result.get("data", "")


async def validate_script(path: str) -> str:
    """Validate a GDScript file and report parse errors."""
    result = await _bridge.send("validate_script", {"path": path})
    return result.get("data", "")


async def attach_script(node_path: str, script_path: str) -> str:
    """Attach a script to a node."""
    result = await _bridge.send("attach_script", {"node_path": node_path, "script_path": script_path})
    return result.get("data", "")

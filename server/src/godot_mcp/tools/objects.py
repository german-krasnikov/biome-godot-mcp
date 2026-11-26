"""Node property and lifecycle tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_node_properties(path: str) -> str:
    """Get all properties of a node at the given scene path."""
    result = await _bridge.send("get_node_properties", {"path": path})
    return result.get("data", "")


async def set_property(path: str, prop: str, value: str) -> str:
    """Set a property on a node. Supports int, float, string, bool, Vector2/3, Color."""
    result = await _bridge.send("set_property", {"path": path, "prop": prop, "value": value})
    return result.get("data", "")


async def create_node(type: str, parent: str, name: str) -> str:
    """Create a new node of given type under parent path with given name."""
    result = await _bridge.send("create_node", {"type": type, "parent": parent, "name": name})
    return result.get("data", "")


async def delete_node(path: str) -> str:
    """Delete (QueueFree) the node at the given scene path."""
    result = await _bridge.send("delete_node", {"path": path})
    return result.get("data", "")


async def call_method(path: str, method: str, args: str = "") -> str:
    """Call a method on a node. args is a comma-separated string of values."""
    result = await _bridge.send("call_method", {"path": path, "method": method, "args": args})
    return result.get("data", "")


async def describe_node(path: str) -> str:
    """Get detailed info about a node: type, groups, metadata, script, children count."""
    result = await _bridge.send("describe_node", {"path": path})
    return result.get("data", "")


async def set_active(path: str, active: bool) -> str:
    """Enable/disable a node's processing via process_mode (Inherit/Disabled)."""
    result = await _bridge.send("set_active", {"path": path, "active": active})
    return result.get("data", "")

"""ClassDB reflection tool: describe_class."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def describe_class(class_name: str) -> str:
    """List properties, methods, and signals of a Godot class via ClassDB."""
    result = await _bridge.send("describe_class", {"class_name": class_name})
    return result.get("data", "")

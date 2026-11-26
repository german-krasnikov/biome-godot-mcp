"""Godot WorldEnvironment/Camera3D environment tools — get/set properties."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def environment(path: str, action: str = "get", param: str = "", value: str = "") -> str:
    """Get or set environment properties on a WorldEnvironment or Camera3D node."""
    result = await _bridge.send("environment", {
        "path": path,
        "action": action,
        "param": param,
        "value": value,
    })
    return result.get("data", "")

"""Project settings tools: get_project_setting, set_project_setting."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_project_setting(key: str) -> str:
    """Read a ProjectSettings value by key."""
    result = await _bridge.send("get_project_setting", {"key": key})
    return result.get("data", "")


async def set_project_setting(key: str, value: str) -> str:
    """Set a ProjectSettings value and save the project."""
    result = await _bridge.send("set_project_setting", {"key": key, "value": value})
    return result.get("data", "")

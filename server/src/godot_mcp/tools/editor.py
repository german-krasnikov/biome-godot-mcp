"""Editor mode and project path tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_editor_mode() -> str:
    """Get the current editor display mode: 'headless' or 'gui'."""
    result = await _bridge.send("get_editor_mode", {})
    return result.get("data", "")


async def get_project_path() -> str:
    """Get the absolute path of the currently open Godot project."""
    result = await _bridge.send("get_project_path", {})
    return result.get("data", "")


async def undo_last() -> str:
    """Undo the last editor action."""
    result = await _bridge.send("undo_last", {})
    return result.get("data", "")


async def get_performance_monitors(monitors: str = "") -> str:
    """Get Godot Performance counters. monitors = comma-separated names (empty = all common)."""
    result = await _bridge.send("get_performance_monitors", {"monitors": monitors})
    return result.get("data", "")


async def get_project_statistics() -> str:
    """Quick project stats: node count, script count, scene count."""
    result = await _bridge.send("get_project_statistics", {})
    return result.get("data", "")

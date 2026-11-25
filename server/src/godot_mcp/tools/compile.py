"""GDScript compile/error check tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_script_errors(path: str = "") -> str:
    """Get GDScript parse errors. Pass path for a specific file, or leave empty for all."""
    result = await _bridge.send("get_script_errors", {"path": path})
    return result.get("data", "")


async def is_compiling() -> str:
    """Check if the editor filesystem is currently scanning/compiling."""
    result = await _bridge.send("is_compiling", {})
    return result.get("data", "")

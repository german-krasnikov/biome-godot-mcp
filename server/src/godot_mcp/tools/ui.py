"""UI hierarchy snapshot tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def ui_snapshot(path: str = "") -> str:
    """Get Control hierarchy as text with rect info."""
    result = await _bridge.send("ui_snapshot", {"path": path})
    return result.get("data", "")

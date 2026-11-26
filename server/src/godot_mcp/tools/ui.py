"""UI hierarchy snapshot tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def ui_snapshot(path: str = "") -> str:
    """Get Control hierarchy as text with rect info."""
    result = await _bridge.send("ui_snapshot", {"path": path})
    return result.get("data", "")


async def click_button_by_text(text: str) -> str:
    """Find and simulate a click on a Button node matching the given text."""
    result = await _bridge.send("click_button_by_text", {"text": text})
    return result.get("data", "")


async def click_control(path: str) -> str:
    """Simulate a click on a Control node at the given scene path."""
    result = await _bridge.send("click_control", {"path": path})
    return result.get("data", "")

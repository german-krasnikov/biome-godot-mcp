"""Viewport screenshot tool."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def screenshot() -> str:
    """Capture the 3D editor viewport and return base64-encoded PNG. 3D viewport only."""
    result = await _bridge.send("screenshot", {})
    return result.get("data", "")


async def screenshot_game() -> str:
    """Capture game viewport screenshot (Play Mode only). Returns base64 PNG."""
    result = await _bridge.send("screenshot_game", {})
    return result.get("data", "")

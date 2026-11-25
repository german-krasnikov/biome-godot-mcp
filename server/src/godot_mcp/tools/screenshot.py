"""Viewport screenshot tool."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def screenshot() -> str:
    """Capture the editor viewport and return base64-encoded PNG."""
    result = await _bridge.send("screenshot", {})
    return result.get("data", "")

"""Render visibility and debug draw tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def render_probe(path: str) -> str:
    """Explain why a 3D node is visible/invisible: check layers and parent chain."""
    result = await _bridge.send("render_probe", {"path": path})
    return result.get("data", "")


async def debug_draw(mode: str = "") -> str:
    """Toggle editor debug draw mode (wireframe, overdraw, etc.)."""
    result = await _bridge.send("debug_draw", {"mode": mode})
    return result.get("data", "")

"""Project export tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def export_project(preset: str = "", path: str = "") -> str:
    """List export presets or trigger a project export."""
    result = await _bridge.send("export_project", {"preset": preset, "path": path})
    return result.get("data", "")

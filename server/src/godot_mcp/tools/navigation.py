"""Navigation baking tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def navigation_bake(path: str) -> str:
    """Bake navigation mesh for a NavigationRegion3D node at path."""
    result = await _bridge.send("navigation_bake", {"path": path})
    return result.get("data", "")

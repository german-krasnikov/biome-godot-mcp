"""Node transform tools: position/rotation/scale and spatial context."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def move_node_transform(
    path: str,
    position: str = "",
    rotation: str = "",
    scale: str = "",
) -> str:
    """Set position/rotation/scale on a 2D or 3D node. Values are comma-separated."""
    result = await _bridge.send(
        "move_node_transform",
        {"path": path, "position": position, "rotation": rotation, "scale": scale},
    )
    return result.get("data", "")


async def get_spatial_context(path: str, radius: float = 10.0) -> str:
    """Get spatial info: global position and nearby siblings within radius."""
    result = await _bridge.send("get_spatial_context", {"path": path, "radius": radius})
    return result.get("data", "")

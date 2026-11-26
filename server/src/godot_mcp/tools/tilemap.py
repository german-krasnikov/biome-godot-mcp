"""TileMap editing tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def tilemap_edit(
    path: str, action: str = "get", layer: int = 0,
    x: int = 0, y: int = 0,
    source_id: int = -1, atlas_x: int = 0, atlas_y: int = 0,
) -> str:
    """TileMap operations: get or set a cell. action: get, set."""
    result = await _bridge.send("tilemap_edit", {
        "path": path, "action": action, "layer": layer,
        "x": x, "y": y,
        "source_id": source_id, "atlas_x": atlas_x, "atlas_y": atlas_y,
    })
    return result.get("data", "")

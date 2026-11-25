"""Godot material tools — inspect and modify material properties."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_material(path: str) -> str:
    """Get properties of the material resource at path."""
    result = await _bridge.send("get_material", {"path": path})
    return result.get("data", "")


async def set_material_property(path: str, property: str, value: str) -> str:
    """Set a property on the material at path, then save."""
    result = await _bridge.send("set_material_property", {
        "path": path,
        "property": property,
        "value": value,
    })
    return result.get("data", "")

"""Godot material tools — inspect and modify material properties."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_material(path: str) -> str:
    """Get properties of the material resource at path."""
    result = await _bridge.send("get_material", {"path": path})
    return result.get("data", "")


async def set_material_property(path: str, prop: str, value: str) -> str:
    """Set a property on the material at path, then save."""
    result = await _bridge.send("set_material_property", {
        "path": path,
        "property": prop,
        "value": value,
    })
    return result.get("data", "")


async def create_material(path: str, shader: str = "StandardMaterial3D") -> str:
    """Create a new material resource and save it at path."""
    result = await _bridge.send("create_material", {"path": path, "shader": shader})
    return result.get("data", "")


async def assign_material(path: str, material: str, slot: int = 0) -> str:
    """Assign material resource to a MeshInstance3D surface slot."""
    result = await _bridge.send("assign_material", {
        "path": path,
        "material": material,
        "slot": slot,
    })
    return result.get("data", "")


async def list_material_properties(path: str) -> str:
    """List all editor-visible properties and their types for a material."""
    result = await _bridge.send("list_material_properties", {"path": path})
    return result.get("data", "")

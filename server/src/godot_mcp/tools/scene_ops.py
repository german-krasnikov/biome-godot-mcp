"""Scene management tools: instance_scene, open_scene, save_scene."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def instance_scene(scene_path: str, parent: str, name: str = "") -> str:
    """Instance a PackedScene as child of a node."""
    result = await _bridge.send("instance_scene", {
        "scene_path": scene_path, "parent": parent, "name": name
    })
    return result.get("data", "")


async def open_scene(path: str) -> str:
    """Open a .tscn file in the editor."""
    result = await _bridge.send("open_scene", {"path": path})
    return result.get("data", "")


async def save_scene() -> str:
    """Save the current scene."""
    result = await _bridge.send("save_scene", {})
    return result.get("data", "")

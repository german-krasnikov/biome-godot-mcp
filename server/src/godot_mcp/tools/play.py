"""Play mode tools: play_scene, stop_scene."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def play_scene(scene_path: str = "") -> str:
    """Start Play Mode. Empty scene_path plays the current scene."""
    result = await _bridge.send("play_scene", {"scene_path": scene_path})
    return result.get("data", "")


async def stop_scene() -> str:
    """Stop Play Mode."""
    result = await _bridge.send("stop_scene", {})
    return result.get("data", "")


async def get_play_state() -> str:
    """Check if Play Mode is running. Returns 'playing' or 'stopped'."""
    result = await _bridge.send("get_play_state", {})
    return result.get("data", "")


async def get_remote_tree(depth: int = 3) -> str:
    """Get the scene tree in Play Mode. Returns remote tree or error if not playing."""
    result = await _bridge.send("get_remote_tree", {"depth": depth})
    return result.get("data", "")


async def runtime_get_property(path: str, prop: str) -> str:
    """Read a node property value during Play Mode."""
    result = await _bridge.send("runtime_get_property", {"path": path, "prop": prop})
    return result.get("data", "")


async def runtime_set_property(path: str, prop: str, value: str) -> str:
    """Set a node property value during Play Mode."""
    result = await _bridge.send("runtime_set_property", {"path": path, "prop": prop, "value": value})
    return result.get("data", "")

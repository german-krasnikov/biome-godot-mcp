"""Godot AnimationPlayer tools — list clips, play, stop, pause, seek."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def animation_player(path: str, action: str = "get", clip: str = "", time: float = 0.0) -> str:
    """Control an AnimationPlayer node: list clips, play, stop, pause, or seek."""
    result = await _bridge.send("animation_player", {
        "path": path,
        "action": action,
        "clip": clip,
        "time": time,
    })
    return result.get("data", "")


async def list_animations(path: str) -> str:
    """List all animation names on an AnimationPlayer node."""
    result = await _bridge.send("list_animations", {"path": path})
    return result.get("data", "")


async def play_animation(path: str, name: str, speed: float = 1.0) -> str:
    """Play a named animation on an AnimationPlayer, optionally at a custom speed."""
    result = await _bridge.send("play_animation", {
        "path": path,
        "name": name,
        "speed": speed,
    })
    return result.get("data", "")


async def stop_animation(path: str) -> str:
    """Stop the currently playing animation on an AnimationPlayer."""
    result = await _bridge.send("stop_animation", {"path": path})
    return result.get("data", "")


async def get_animation(path: str, name: str) -> str:
    """Get track count, length, and loop mode for a named animation."""
    result = await _bridge.send("get_animation", {"path": path, "name": name})
    return result.get("data", "")

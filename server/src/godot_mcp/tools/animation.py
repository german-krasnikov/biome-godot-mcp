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

"""Godot timeline tools — AnimationPlayer track and keyframe editing."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def list_timeline_tracks(path: str, animation: str) -> str:
    """List all tracks in an animation (type and node path per track)."""
    result = await _bridge.send("list_timeline_tracks", {
        "path": path,
        "animation": animation,
    })
    return result.get("data", "")


async def add_timeline_track(path: str, animation: str, type: str, target: str) -> str:
    """Add a track to an animation; type is value/method/bezier."""
    result = await _bridge.send("add_timeline_track", {
        "path": path,
        "animation": animation,
        "type": type,
        "target": target,
    })
    return result.get("data", "")


async def set_timeline_key(
    path: str, animation: str, track: int, time: float, value: str
) -> str:
    """Insert or update a keyframe on a track at the given time."""
    result = await _bridge.send("set_timeline_key", {
        "path": path,
        "animation": animation,
        "track": track,
        "time": time,
        "value": value,
    })
    return result.get("data", "")


async def get_timeline_keys(path: str, animation: str, track: int) -> str:
    """Get all keyframes (time + value) from a track."""
    result = await _bridge.send("get_timeline_keys", {
        "path": path,
        "animation": animation,
        "track": track,
    })
    return result.get("data", "")


async def play_timeline(path: str, animation: str, from_time: float = 0.0) -> str:
    """Play an animation from a specific time offset."""
    result = await _bridge.send("play_timeline", {
        "path": path,
        "animation": animation,
        "from_time": from_time,
    })
    return result.get("data", "")


async def stop_timeline(path: str) -> str:
    """Stop timeline playback on an AnimationPlayer."""
    result = await _bridge.send("stop_timeline", {"path": path})
    return result.get("data", "")

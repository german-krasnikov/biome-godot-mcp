"""Audio bus management tools."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def audio_bus(action: str = "list", bus: str = "", volume_db: float = 0.0) -> str:
    """Audio bus management: list buses, get/set volume, mute/unmute."""
    result = await _bridge.send("audio_bus", {
        "action": action, "bus": bus, "volume_db": volume_db,
    })
    return result.get("data", "")

"""Batch node inspection tool."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def inspect(paths: str) -> str:
    """Get properties of N nodes in one call. paths is comma-separated."""
    result = await _bridge.send("inspect", {"paths": paths})
    return result.get("data", "")

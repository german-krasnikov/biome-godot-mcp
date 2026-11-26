"""Godot scene fingerprint tool — hash scene state for before/after comparison."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def fingerprint(depth: int = 5) -> str:
    """Hash the current scene state for before/after comparison."""
    result = await _bridge.send("fingerprint", {"depth": depth})
    return result.get("data", "")

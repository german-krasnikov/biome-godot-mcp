"""Simulate input actions in Play Mode."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def simulate_input(action: str, pressed: bool = True, strength: float = 1.0) -> str:
    """Simulate an input action in Play Mode."""
    result = await _bridge.send(
        "simulate_input",
        {"action": action, "pressed": pressed, "strength": strength},
    )
    return result.get("data", "")


async def record_input(action: str = "start") -> str:
    """Start, stop, or query status of input event recording."""
    result = await _bridge.send("record_input", {"action": action})
    return result.get("data", "")


async def replay_input(events: str) -> str:
    """Replay recorded input events (pass the string returned by record_input stop)."""
    result = await _bridge.send("replay_input", {"events": events})
    return result.get("data", "")

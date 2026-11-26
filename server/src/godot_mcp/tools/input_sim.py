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

"""Batch command execution tool."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def batch(ops: list[str]) -> str:
    """Execute multiple commands in one round-trip. Each op is a command string."""
    result = await _bridge.send("batch", {"ops": ops})
    return result.get("data", "")


async def batch_execute_atomic(ops: str) -> str:
    """Execute multiple commands atomically; undo all on first error."""
    result = await _bridge.send("batch_execute_atomic", {"ops": ops})
    return result.get("data", "")

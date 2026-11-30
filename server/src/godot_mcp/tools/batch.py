"""Batch command execution tool with metrics."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def batch(ops: list[str]) -> str:
    """Execute multiple commands in one round-trip. Each op is a command string."""
    result = await _bridge.send("batch", {"ops": ops})
    n = len(ops) if isinstance(ops, list) else 1
    rtt_saved = max(0, n - 1)
    data = result.get("data", "")
    return f"{data}\nbatch: {n} cmds, {rtt_saved} rtt saved"


async def batch_execute_atomic(ops: str) -> str:
    """Execute multiple commands atomically; undo all on first error."""
    result = await _bridge.send("batch_execute_atomic", {"ops": ops})
    return result.get("data", "")

"""Godot signal tools — list, wire, and inspect signal connections."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def list_signals(path: str) -> str:
    """List all signals defined on the node at path."""
    result = await _bridge.send("list_signals", {"path": path})
    return result.get("data", "")


async def wire_signal(path: str, signal: str, target_path: str, target_method: str) -> str:
    """Connect a signal on a node to a method on another node."""
    result = await _bridge.send("wire_signal", {
        "path": path,
        "signal": signal,
        "target_path": target_path,
        "target_method": target_method,
    })
    return result.get("data", "")


async def disconnect_signal(path: str, signal_name: str, target_path: str, target_method: str) -> str:
    """Disconnect a signal from a target node method."""
    result = await _bridge.send("disconnect_signal", {
        "path": path,
        "signal_name": signal_name,
        "target_path": target_path,
        "target_method": target_method,
    })
    return result.get("data", "")


async def get_signal_connections(path: str, signal: str) -> str:
    """Get all connections for the named signal on the node at path."""
    result = await _bridge.send("get_signal_connections", {"path": path, "signal": signal})
    return result.get("data", "")

"""Batch node inspection tool."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def inspect(paths: str) -> str:
    """Get properties of N nodes in one call. paths is comma-separated."""
    result = await _bridge.send("inspect", {"paths": paths})
    return result.get("data", "")


async def monitor_properties(paths_props: str) -> str:
    """Get current values of multiple node properties. paths_props: comma-sep path|prop pairs."""
    result = await _bridge.send("monitor_properties", {"paths_props": paths_props})
    return result.get("data", "")

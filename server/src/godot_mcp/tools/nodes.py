"""Node manipulation tools: rename, reparent, duplicate."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def rename_node(path: str, new_name: str) -> str:
    """Rename a node in the scene tree."""
    result = await _bridge.send("rename_node", {"path": path, "new_name": new_name})
    return result.get("data", "")


async def reparent_node(path: str, new_parent: str) -> str:
    """Move a node to a new parent."""
    result = await _bridge.send("reparent_node", {"path": path, "new_parent": new_parent})
    return result.get("data", "")


async def duplicate_node(path: str, new_name: str = "") -> str:
    """Duplicate a node, optionally renaming the copy."""
    result = await _bridge.send("duplicate_node", {"path": path, "new_name": new_name})
    return result.get("data", "")


async def scatter_nodes(
    type: str, parent: str, count: int,
    pattern: str = "random", spread: float = 5.0
) -> str:
    """Mass-place nodes in a pattern (grid, random, circle) under a parent."""
    result = await _bridge.send("scatter_nodes", {
        "type": type, "parent": parent, "count": count,
        "pattern": pattern, "spread": spread,
    })
    return result.get("data", "")

"""Scene graph tools: get_scene_tree, find_nodes."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_scene_tree(depth: int = 3) -> str:
    """Get the scene tree with optional depth limit."""
    result = await _bridge.send("get_scene_tree", {"depth": depth})
    return result.get("data", "")


async def find_nodes(pattern: str, type_filter: str = "") -> str:
    """Find nodes matching a glob pattern and optional type filter."""
    args: dict = {"pattern": pattern}
    if type_filter:
        args["type_filter"] = type_filter
    result = await _bridge.send("find_nodes", args)
    return result.get("data", "")


async def get_groups() -> str:
    """List all node groups in the scene and which nodes belong to each."""
    result = await _bridge.send("get_groups", {})
    return result.get("data", "")

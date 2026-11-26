"""Editor selection tools: get and set the selected nodes."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_selection() -> str:
    """Get the currently selected nodes in the editor."""
    result = await _bridge.send("get_selection", {})
    return result.get("data", "")


async def select_node(path: str) -> str:
    """Select a node in the editor's SceneTree by path."""
    result = await _bridge.send("select_node", {"path": path})
    return result.get("data", "")

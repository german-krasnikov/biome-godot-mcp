"""Scene graph tools: get_scene_tree, get_node_children, find_nodes."""
from biome_editor.engine_response import mcp_tool_result
from fastmcp.tools import ToolResult

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_scene_tree(
    depth: int = 3, format: str = "legacy", root_id: str = "", max_nodes: int = -1,
    include_ids: bool = False,
) -> str | ToolResult:
    """Get the addressed scene tree with native limits."""
    result = await _bridge.send("get_scene_tree", {
        "depth": depth, "format": format, "root_id": root_id,
        "max_nodes": max_nodes, "include_ids": include_ids,
    })
    return mcp_tool_result(result, structured=format != "legacy")


async def get_node_children(path: str, page_size: int = 50, cursor: str = "") -> str | ToolResult:
    """Read one cursor page of direct children."""
    result = await _bridge.send("get_node_children", {"path": path, "page_size": page_size, "cursor": cursor})
    return mcp_tool_result(result, structured=True)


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

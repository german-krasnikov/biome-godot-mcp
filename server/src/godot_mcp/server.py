"""MCP server entry point for biome-godot-mcp."""
from mcp.server.fastmcp import FastMCP

from . import resources
from .bridge import GodotBridge
from .tools.generated.catalog_tools import register_all

mcp = FastMCP("biome-godot-mcp")
_bridge = GodotBridge()

register_all(mcp, _bridge)
resources.register(_bridge)


@mcp.resource("godot://scene_tree")
async def _scene_tree_resource() -> str:
    """Current scene tree as text."""
    return await resources.scene_tree_resource()


@mcp.resource("godot://project_info")
async def _project_info_resource() -> str:
    """Project path and editor mode."""
    return await resources.project_info_resource()


@mcp.resource("godot://audit_log")
async def _audit_log_resource() -> str:
    """Last 200 MCP tool calls."""
    return await resources.audit_log_resource()


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

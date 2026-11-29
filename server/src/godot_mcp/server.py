"""MCP server entry point for biome-godot-mcp."""
from biome_mcp.mcp.compose import (
    CompactMCP,
    forbid_extra_properties,
    strip_titles,
    truncate_descriptions,
)

from . import resources
from .bridge import GodotBridge
from .tools._generated_server import register_all

mcp = CompactMCP(
    "biome-godot-mcp",
    schema_hooks=[strip_titles, forbid_extra_properties, truncate_descriptions(80)],
    reject_unknown_args=True,
    etag_cache=False,
)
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

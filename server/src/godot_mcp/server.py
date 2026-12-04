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


def _register_skills() -> None:
    from biome_mcp.mcp.skills import register_skills

    from .skills import BATCH_SKILL
    from .tools._generated_catalog import TOOL_CATALOG

    groups: dict[str, list[str]] = {}
    for name, tool in TOOL_CATALOG.items():
        groups.setdefault(tool["category"], []).append(name)
    namespace_help = {key: ", ".join(sorted(names)) for key, names in sorted(groups.items())}
    catalog = "\n".join(f"{key}: {names}" for key, names in namespace_help.items())
    register_skills(mcp, batch=BATCH_SKILL, catalog_text=catalog, namespace_help=namespace_help)


_register_skills()


def main() -> None:
    mcp.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()

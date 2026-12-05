"""MCP stdio server with full and compact profiles."""

from biome_editor.engine_profile import create_engine_server, register_engine_surface
from biome_editor.engine_response import mcp_tool_result
from biome_editor.public_names import validate_public_catalog
from biome_mcp.mcp.compose import forbid_extra_properties, strip_titles, truncate_descriptions

from . import resources
from .bridge import GodotBridge
from .skills import BATCH_SKILL
from .tools._generated_catalog import TOOL_CATALOG
from .tools._generated_server import register_all


class _MCPBridge:
    """Keep editor failures visible when legacy tool modules read only the data field."""

    def __init__(self, bridge: GodotBridge):
        self._bridge = bridge

    def __getattr__(self, name):
        return getattr(self._bridge, name)

    async def send(self, *args, **kwargs):
        reply = await self._bridge.send(*args, **kwargs)
        if isinstance(reply, dict) and reply.get("ok") is False:
            mcp_tool_result(reply)
        return reply


def create_server(bridge: GodotBridge | None = None, *, compact: bool = False):
    validate_public_catalog("godot", TOOL_CATALOG)
    server = create_engine_server(
        "biome-godot-mcp",
        catalog=TOOL_CATALOG,
        compact=compact,
        schema_hooks=[strip_titles, forbid_extra_properties, truncate_descriptions(80)],
        reject_unknown_args=True,
        etag_cache=False,
    )
    adapter = _MCPBridge(bridge if bridge is not None else GodotBridge())
    register_all(server, adapter)
    resources.register(adapter)

    @server.resource("godot://scene_tree")
    async def _scene_tree_resource() -> str:
        """Current scene tree as text."""
        return await resources.scene_tree_resource()

    @server.resource("godot://project_info")
    async def _project_info_resource() -> str:
        """Project path and editor mode."""
        return await resources.project_info_resource()

    @server.resource("godot://audit_log")
    async def _audit_log_resource() -> str:
        """Last 200 MCP tool calls."""
        return await resources.audit_log_resource()

    register_engine_surface(server, batch=BATCH_SKILL)
    return server


_bridge = GodotBridge()
mcp = create_server(_bridge)


def main(*, compact: bool = False) -> None:
    server = create_server(_bridge, compact=True) if compact else mcp
    server.run(transport="stdio", show_banner=False)


if __name__ == "__main__":
    main()

"""MCP server entry point for godot-biome-mcp."""
from mcp.server.fastmcp import FastMCP

from .bridge import GodotBridge
from .tools import assets, batch, compile, console, editor, materials, objects, playtest, scene, screenshot, signals, testing, verify
from .tools import meta, help_tool
from . import resources

mcp = FastMCP("godot-biome-mcp")
_bridge = GodotBridge()

# Wire bridge into tool modules
scene.register(_bridge)
objects.register(_bridge)
console.register(_bridge)
screenshot.register(_bridge)
batch.register(_bridge)
signals.register(_bridge)
playtest.register(_bridge)
assets.register(_bridge)
materials.register(_bridge)
testing.register(_bridge)
compile.register(_bridge)
verify.register(_bridge)
editor.register(_bridge)
resources.register(_bridge)


# --- Tool registrations ---

@mcp.tool()
async def get_scene_tree(depth: int = 3) -> str:
    """Get the scene tree with optional depth limit."""
    return await scene.get_scene_tree(depth=depth)


@mcp.tool()
async def find_nodes(pattern: str, type_filter: str = "") -> str:
    """Find nodes matching a glob pattern and optional type filter."""
    return await scene.find_nodes(pattern=pattern, type_filter=type_filter)


@mcp.tool()
async def get_node_properties(path: str) -> str:
    """Get all properties of a node at the given scene path."""
    return await objects.get_node_properties(path=path)


@mcp.tool()
async def set_property(path: str, prop: str, value: str) -> str:
    """Set a property on a node."""
    return await objects.set_property(path=path, prop=prop, value=value)


@mcp.tool()
async def create_node(node_type: str, parent: str, name: str) -> str:
    """Create a new node under parent path."""
    return await objects.create_node(type=node_type, parent=parent, name=name)


@mcp.tool()
async def delete_node(path: str) -> str:
    """Delete (QueueFree) the node at the given scene path."""
    return await objects.delete_node(path=path)


@mcp.tool()
async def get_console(count: int = 50) -> str:
    """Get the last N console log entries from Godot."""
    return await console.get_console(count=count)


@mcp.tool()
async def console_mark(label: str = "") -> str:
    """Create a console watermark. Returns mark_id."""
    return await console.console_mark(label=label)


@mcp.tool()
async def get_console_since(mark_id: str, count: int = 500) -> str:
    """Get console entries after a watermark."""
    return await console.get_console_since(mark_id=mark_id, count=count)


@mcp.tool()
async def godot_screenshot() -> str:
    """Capture the editor viewport as base64 PNG."""
    return await screenshot.screenshot()


@mcp.tool()
async def godot_batch(ops: list) -> str:
    """Execute multiple commands in one round-trip."""
    return await batch.batch(ops=ops)


@mcp.tool()
async def list_signals(path: str) -> str:
    """List all signals defined on the node at path."""
    return await signals.list_signals(path=path)


@mcp.tool()
async def wire_signal(path: str, signal: str, target_path: str, target_method: str) -> str:
    """Connect a signal on a node to a method on another node."""
    return await signals.wire_signal(
        path=path, signal=signal, target_path=target_path, target_method=target_method
    )


@mcp.tool()
async def get_signal_connections(path: str, signal: str) -> str:
    """Get all connections for the named signal on the node at path."""
    return await signals.get_signal_connections(path=path, signal=signal)


@mcp.tool()
async def list_assets(path: str = "res://", ext: str = None) -> str:
    """List assets in a folder, optionally filtered by extension."""
    return await assets.list_assets(path=path, ext=ext)


@mcp.tool()
async def get_asset_info(path: str) -> str:
    """Get type and dependency info for an asset."""
    return await assets.get_asset_info(path=path)


@mcp.tool()
async def create_resource(resource_type: str, path: str, properties: dict = None) -> str:
    """Create a new .tres resource of the given Godot type."""
    return await assets.create_resource(resource_type=resource_type, path=path, properties=properties)


@mcp.tool()
async def import_asset(path: str) -> str:
    """Trigger an asset filesystem scan to import or re-import a file."""
    return await assets.import_asset(path=path)


@mcp.tool()
async def run_playtest(
    script: str = None, path: str = None, timeout: float = 30, abort_on_fail: bool = True
) -> str:
    """Run a Playtest DSL script against the current Godot scene."""
    return await playtest.run_playtest(
        script=script, path=path, timeout=timeout, abort_on_fail=abort_on_fail
    )


@mcp.tool()
async def get_material(path: str) -> str:
    """Get properties of the material at the given resource path."""
    return await materials.get_material(path=path)


@mcp.tool()
async def set_material_property(path: str, prop: str, value: str) -> str:
    """Set a property on a material resource and save it."""
    return await materials.set_material_property(path=path, prop=prop, value=value)


@mcp.tool()
async def run_tests(name_filter: str = None, path: str = None) -> str:
    """Run GUT tests. Returns run_id for use with get_test_run."""
    return await testing.run_tests(name_filter=name_filter, path=path)


@mcp.tool()
async def get_test_run(run_id: str) -> str:
    """Get results for a previously started test run."""
    return await testing.get_test_run(run_id=run_id)


@mcp.tool()
async def run_tests_wait(name_filter: str = None, path: str = None, timeout: float = 120) -> str:
    """Run GUT tests and wait for results. Returns pass/fail summary."""
    return await testing.run_tests_wait(name_filter=name_filter, path=path, timeout=timeout)


@mcp.tool()
async def get_script_errors(path: str = "") -> str:
    """Get GDScript parse errors for a specific file or the whole project."""
    return await compile.get_script_errors(path=path)


@mcp.tool()
async def is_compiling() -> str:
    """Check if the editor filesystem is currently scanning."""
    return await compile.is_compiling()


@mcp.tool()
async def verify_after_change() -> str:
    """Verify the project after a mutation: script errors + compile status."""
    return await verify.verify_after_change()


@mcp.tool()
async def validate_references() -> str:
    """Scan scene and resource files for broken ExtResource references."""
    return await verify.validate_references()


@mcp.tool()
async def get_editor_mode() -> str:
    """Get the current editor display mode: 'headless' or 'gui'."""
    return await editor.get_editor_mode()


@mcp.tool()
async def get_project_path() -> str:
    """Get the absolute path of the currently open Godot project."""
    return await editor.get_project_path()


@mcp.tool()
async def set_effort(level: int) -> str:
    """Set effort level 1-5 to control how many tools are visible. Lower = fewer tools."""
    return await meta.set_effort(level)


@mcp.tool()
async def get_effort() -> str:
    """Get the current effort level (1-5)."""
    return await meta.get_effort()


@mcp.tool()
async def godot_help(tool_name: str = None) -> str:
    """Get documentation for a tool, or list all available tools when tool_name is omitted."""
    return await help_tool.help(tool_name=tool_name)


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

"""MCP server entry point for godot-biome-mcp."""
from mcp.server.fastmcp import FastMCP

from .bridge import GodotBridge
from .tools import assets, batch, compile, console, editor, filesystem, materials, nodes, objects, play, playtest, reflection, scene, scene_ops, screenshot, scripts, settings, signals, testing, verify
from .tools import meta, help_tool, selection, transform, inspect_tool
from . import resources

mcp = FastMCP("godot-biome-mcp")
_bridge = GodotBridge()

# Wire bridge into tool modules
scene.register(_bridge)
objects.register(_bridge)
nodes.register(_bridge)
scene_ops.register(_bridge)
scripts.register(_bridge)
play.register(_bridge)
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
filesystem.register(_bridge)
reflection.register(_bridge)
settings.register(_bridge)
resources.register(_bridge)
selection.register(_bridge)
transform.register(_bridge)
inspect_tool.register(_bridge)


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


# --- Node manipulation ---

@mcp.tool()
async def rename_node(path: str, new_name: str) -> str:
    """Rename a node in the scene tree."""
    return await nodes.rename_node(path=path, new_name=new_name)


@mcp.tool()
async def reparent_node(path: str, new_parent: str) -> str:
    """Move a node to a new parent in the scene tree."""
    return await nodes.reparent_node(path=path, new_parent=new_parent)


@mcp.tool()
async def duplicate_node(path: str, new_name: str = "") -> str:
    """Duplicate a node, optionally renaming the copy."""
    return await nodes.duplicate_node(path=path, new_name=new_name)


# --- Scene management ---

@mcp.tool()
async def instance_scene(scene_path: str, parent: str, name: str = "") -> str:
    """Instance a PackedScene as child of a node."""
    return await scene_ops.instance_scene(scene_path=scene_path, parent=parent, name=name)


@mcp.tool()
async def open_scene(path: str) -> str:
    """Open a .tscn file in the editor."""
    return await scene_ops.open_scene(path=path)


@mcp.tool()
async def save_scene() -> str:
    """Save the current scene."""
    return await scene_ops.save_scene()


# --- Scripts ---

@mcp.tool()
async def read_script(path: str) -> str:
    """Read the contents of a GDScript or C# file."""
    return await scripts.read_script(path=path)


@mcp.tool()
async def write_script(path: str, content: str) -> str:
    """Write/create a script file. Path must start with res://."""
    return await scripts.write_script(path=path, content=content)


@mcp.tool()
async def attach_script(node_path: str, script_path: str) -> str:
    """Attach a script to a node."""
    return await scripts.attach_script(node_path=node_path, script_path=script_path)


# --- Play mode ---

@mcp.tool()
async def play_scene(scene_path: str = "") -> str:
    """Start Play Mode. Empty scene_path plays the current scene."""
    return await play.play_scene(scene_path=scene_path)


@mcp.tool()
async def stop_scene() -> str:
    """Stop Play Mode."""
    return await play.stop_scene()


@mcp.tool()
async def get_play_state() -> str:
    """Check if Play Mode is running. Returns 'playing' or 'stopped'."""
    return await play.get_play_state()


@mcp.tool()
async def describe_class(class_name: str) -> str:
    """List properties, methods, and signals of a Godot class via ClassDB."""
    return await reflection.describe_class(class_name=class_name)


@mcp.tool()
async def disconnect_signal(path: str, signal_name: str, target_path: str, target_method: str) -> str:
    """Disconnect a signal from a target node method."""
    return await signals.disconnect_signal(
        path=path, signal_name=signal_name, target_path=target_path, target_method=target_method
    )


@mcp.tool()
async def read_file(path: str) -> str:
    """Read any file from res://. Path must start with res://."""
    return await filesystem.read_file(path=path)


@mcp.tool()
async def list_dir(path: str) -> str:
    """List directory contents with file type indicators."""
    return await filesystem.list_dir(path=path)


@mcp.tool()
async def search_files(pattern: str, path: str = "res://") -> str:
    """Search for files matching a glob pattern in the project."""
    return await filesystem.search_files(pattern=pattern, path=path)


@mcp.tool()
async def get_project_setting(key: str) -> str:
    """Read a ProjectSettings value by key."""
    return await settings.get_project_setting(key=key)


@mcp.tool()
async def set_project_setting(key: str, value: str) -> str:
    """Set a ProjectSettings value and save the project."""
    return await settings.set_project_setting(key=key, value=value)


@mcp.tool()
async def undo_last() -> str:
    """Undo the last editor action."""
    return await editor.undo_last()


@mcp.tool()
async def call_method(path: str, method: str, args: str = "") -> str:
    """Call a method on a node. args is comma-separated values."""
    return await objects.call_method(path=path, method=method, args=args)


@mcp.tool()
async def validate_script(path: str) -> str:
    """Validate a GDScript file and report parse errors."""
    return await scripts.validate_script(path=path)


# --- Selection ---

@mcp.tool()
async def get_selection() -> str:
    """Get the currently selected nodes in the editor."""
    return await selection.get_selection()


@mcp.tool()
async def select_node(path: str) -> str:
    """Select a node in the editor's SceneTree by path."""
    return await selection.select_node(path=path)


# --- Describe node ---

@mcp.tool()
async def describe_node(path: str) -> str:
    """Get detailed info about a node: type, groups, metadata, script, children count."""
    return await objects.describe_node(path=path)


# --- Transform ---

@mcp.tool()
async def move_node_transform(
    path: str, position: str = "", rotation: str = "", scale: str = ""
) -> str:
    """Set position/rotation/scale on a 2D or 3D node. Values are comma-separated."""
    return await transform.move_node_transform(
        path=path, position=position, rotation=rotation, scale=scale
    )


@mcp.tool()
async def get_spatial_context(path: str, radius: float = 10.0) -> str:
    """Get spatial info: global position and nearby siblings within radius."""
    return await transform.get_spatial_context(path=path, radius=radius)


# --- Inspect ---

@mcp.tool()
async def inspect(paths: str) -> str:
    """Batch inspect: get properties of N nodes in one call. paths is comma-separated."""
    return await inspect_tool.inspect(paths=paths)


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

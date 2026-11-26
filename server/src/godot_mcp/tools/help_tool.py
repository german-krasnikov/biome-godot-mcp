"""Help tool: documentation for all Godot MCP tools."""

TOOL_DOCS: dict = {
    "get_scene_tree": {
        "summary": "Get the Godot scene tree hierarchy",
        "args": {"depth": "Max depth (default 3)"},
        "example": "get_scene_tree(depth=2)",
        "related": ["find_nodes", "get_node_properties"],
    },
    "find_nodes": {
        "summary": "Find nodes matching a glob pattern",
        "args": {"pattern": "Glob pattern", "type_filter": "Node type (optional)"},
        "example": "find_nodes(pattern='Enemy*')",
        "related": ["get_scene_tree", "get_node_properties"],
    },
    "get_node_properties": {
        "summary": "Get all properties of a node at the given scene path",
        "args": {"path": "Scene path like /root/Enemy"},
        "example": "get_node_properties(path='/root/Enemy')",
        "related": ["set_property"],
    },
    "set_property": {
        "summary": "Set a property on a node",
        "args": {"path": "Scene path", "prop": "Property name", "value": "New value"},
        "example": "set_property(path='/root/Enemy', prop='position', value='1,2,3')",
        "related": ["get_node_properties"],
    },
    "create_node": {
        "summary": "Create a new node under a parent path",
        "args": {"type": "Godot node type", "parent": "Parent path", "name": "Node name"},
        "example": "create_node(type='Node3D', parent='/root', name='Enemy')",
        "related": ["delete_node"],
    },
    "delete_node": {
        "summary": "Delete (QueueFree) the node at the given scene path",
        "args": {"path": "Scene path to delete"},
        "example": "delete_node(path='/root/Enemy')",
        "related": ["create_node"],
    },
    "get_console": {
        "summary": "Get the last N console log entries from Godot",
        "args": {"count": "Number of entries (default 50)"},
        "example": "get_console(count=100)",
        "related": ["console_mark", "get_console_since"],
    },
    "console_mark": {
        "summary": "Create a console watermark for filtering subsequent logs",
        "args": {"label": "Optional label"},
        "example": "console_mark(label='before_spawn')",
        "related": ["get_console_since"],
    },
    "get_console_since": {
        "summary": "Get console entries after a watermark",
        "args": {"mark_id": "Mark ID from console_mark", "count": "Max entries"},
        "example": "get_console_since(mark_id='mark:1234567890')",
        "related": ["console_mark"],
    },
    "godot_screenshot": {
        "summary": "Capture the editor viewport as base64 PNG",
        "args": {},
        "example": "godot_screenshot()",
        "related": [],
    },
    "godot_batch": {
        "summary": "Execute multiple commands in one round-trip",
        "args": {"ops": "List of operation strings"},
        "example": "godot_batch(ops=['get_scene_tree', 'get_console'])",
        "related": [],
    },
    "list_signals": {
        "summary": "List all signals defined on the node at path",
        "args": {"path": "Scene path"},
        "example": "list_signals(path='/root/Enemy')",
        "related": ["wire_signal", "get_signal_connections"],
    },
    "wire_signal": {
        "summary": "Connect a signal on a node to a method on another node",
        "args": {
            "path": "Source node path",
            "signal": "Signal name",
            "target_path": "Target node path",
            "target_method": "Method name",
        },
        "example": "wire_signal(path='/root/Enemy', signal='died', target_path='/root/GM', target_method='on_enemy_died')",
        "related": ["list_signals", "get_signal_connections"],
    },
    "get_signal_connections": {
        "summary": "Get all connections for the named signal on a node",
        "args": {"path": "Scene path", "signal": "Signal name"},
        "example": "get_signal_connections(path='/root/Enemy', signal='died')",
        "related": ["list_signals", "wire_signal"],
    },
    "list_assets": {
        "summary": "List assets in a folder, optionally filtered by extension",
        "args": {"path": "Folder path (default res://)", "ext": "Extension filter"},
        "example": "list_assets(path='res://scenes/', ext='.tscn')",
        "related": ["get_asset_info", "import_asset", "create_resource"],
    },
    "get_asset_info": {
        "summary": "Get type and dependency info for an asset",
        "args": {"path": "Asset path (e.g. res://scenes/main.tscn)"},
        "example": "get_asset_info(path='res://scenes/main.tscn')",
        "related": ["list_assets"],
    },
    "create_resource": {
        "summary": "Create a new .tres resource of a given Godot type",
        "args": {"resource_type": "Godot resource class", "path": "res:// save path", "properties": "Optional dict"},
        "example": "create_resource(resource_type='ShaderMaterial', path='res://materials/new.tres')",
        "related": ["list_assets", "import_asset"],
    },
    "import_asset": {
        "summary": "Trigger a filesystem scan to import or re-import a file",
        "args": {"path": "Asset path"},
        "example": "import_asset(path='res://textures/new.png')",
        "related": ["list_assets"],
    },
    "get_material": {
        "summary": "Get properties of a material resource",
        "args": {"path": "Resource path (e.g. res://materials/my.tres)"},
        "example": "get_material(path='res://materials/enemy.tres')",
        "related": ["set_material_property"],
    },
    "set_material_property": {
        "summary": "Set a property on a material and save to disk",
        "args": {"path": "Resource path", "prop": "Property name", "value": "New value"},
        "example": "set_material_property(path='res://materials/enemy.tres', prop='albedo_color', value='1,0,0,1')",
        "related": ["get_material"],
    },
    "get_test_run": {
        "summary": "Get results for a previously started test run",
        "args": {"run_id": "Run ID from run_tests"},
        "example": "get_test_run(run_id='abc123')",
        "related": ["run_tests", "run_tests_wait"],
    },
    "run_playtest": {
        "summary": "Run a Playtest DSL script against the current Godot scene",
        "args": {"script": "DSL script string", "path": "Path to .playtest file", "timeout": "Seconds"},
        "example": "run_playtest(script='ASSERT /root/Enemy|health == 100')",
        "related": [],
    },
    "get_script_errors": {
        "summary": "Get GDScript parse errors for a file or the whole project",
        "args": {"path": "File path (empty = all)"},
        "example": "get_script_errors()",
        "related": ["is_compiling", "verify_after_change"],
    },
    "is_compiling": {
        "summary": "Check if the editor filesystem is currently scanning",
        "args": {},
        "example": "is_compiling()",
        "related": ["get_script_errors"],
    },
    "verify_after_change": {
        "summary": "Verify the project after a mutation: script errors + compile status",
        "args": {},
        "example": "verify_after_change()",
        "related": ["get_script_errors", "validate_references"],
    },
    "validate_references": {
        "summary": "Scan scene and resource files for broken ExtResource references",
        "args": {},
        "example": "validate_references()",
        "related": ["verify_after_change"],
    },
    "run_tests": {
        "summary": "Run GUT tests. Returns run_id for use with get_test_run",
        "args": {"filter": "Test filter", "path": "Test path"},
        "example": "run_tests(filter='TestPlayer')",
        "related": ["get_test_run", "run_tests_wait"],
    },
    "run_tests_wait": {
        "summary": "Run GUT tests and wait for results",
        "args": {"filter": "Test filter", "path": "Test path", "timeout": "Max seconds"},
        "example": "run_tests_wait(timeout=60)",
        "related": ["run_tests"],
    },
    "get_editor_mode": {
        "summary": "Get the current editor display mode: headless or gui",
        "args": {},
        "example": "get_editor_mode()",
        "related": ["get_project_path"],
    },
    "get_project_path": {
        "summary": "Get the absolute path of the currently open Godot project",
        "args": {},
        "example": "get_project_path()",
        "related": ["get_editor_mode"],
    },
    "set_effort": {
        "summary": "Set effort level 1-5 to control how many tools are visible",
        "args": {"level": "1=minimal(5 tools) … 5=full(all)"},
        "example": "set_effort(level=3)",
        "related": ["get_effort"],
    },
    "get_effort": {
        "summary": "Get the current effort level",
        "args": {},
        "example": "get_effort()",
        "related": ["set_effort"],
    },
    "help": {
        "summary": "Get documentation for a tool or list all available tools",
        "args": {"tool_name": "Tool name (omit for full list)"},
        "example": "help(tool_name='get_scene_tree')",
        "related": [],
    },
}


def _format_doc(name: str, doc: dict) -> str:
    lines = [f"## {name}", doc["summary"]]
    if doc.get("args"):
        lines.append("\nArgs:")
        for arg, desc in doc["args"].items():
            lines.append(f"  {arg}: {desc}")
    if doc.get("example"):
        lines.append(f"\nExample: {doc['example']}")
    if doc.get("related"):
        lines.append(f"Related: {', '.join(doc['related'])}")
    return "\n".join(lines)


async def help(tool_name: str = None) -> str:
    """Get documentation for a specific tool, or list all tools."""
    if tool_name:
        doc = TOOL_DOCS.get(tool_name)
        if doc:
            return _format_doc(tool_name, doc)
        return f"Unknown tool: '{tool_name}'. Use help() for the full list."
    lines = ["# Godot MCP Tools\n"]
    for name, doc in TOOL_DOCS.items():
        lines.append(f"- **{name}**: {doc['summary']}")
    return "\n".join(lines)

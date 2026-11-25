"""Meta tools: effort slider (set_effort, get_effort)."""

EFFORT_LEVELS: dict = {
    1: ["get_scene_tree", "set_property", "screenshot", "get_console", "batch"],
    2: [
        "get_scene_tree", "set_property", "screenshot", "get_console", "batch",
        "find_nodes", "create_node", "delete_node", "get_node_properties", "run_playtest",
    ],
    3: [
        "get_scene_tree", "set_property", "screenshot", "get_console", "batch",
        "find_nodes", "create_node", "delete_node", "get_node_properties", "run_playtest",
        "list_signals", "wire_signal", "get_signal_connections",
        "list_assets", "get_asset_info",
    ],
    4: [
        "get_scene_tree", "set_property", "screenshot", "get_console", "batch",
        "find_nodes", "create_node", "delete_node", "get_node_properties", "run_playtest",
        "list_signals", "wire_signal", "get_signal_connections",
        "list_assets", "get_asset_info",
        "run_tests", "run_tests_wait", "get_script_errors",
        "verify_after_change", "get_editor_mode", "get_project_path",
        "is_compiling", "validate_references", "get_material",
    ],
    5: None,  # all tools
}

_current_effort: int = 5


async def set_effort(level: int) -> str:
    """Set effort level 1-5. Lower = fewer tools visible."""
    global _current_effort
    _current_effort = max(1, min(5, level))
    return f"ok effort={_current_effort}"


async def get_effort() -> str:
    """Get the current effort level."""
    return f"effort={_current_effort}"

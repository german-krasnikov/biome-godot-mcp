"""Meta tools: effort slider (set_effort, get_effort)."""

_LEVEL_1 = [
    "get_scene_tree", "set_property", "godot_screenshot", "get_console", "godot_batch",
]
_LEVEL_2 = _LEVEL_1 + [
    "find_nodes", "create_node", "delete_node", "get_node_properties", "run_playtest",
]
_LEVEL_3 = _LEVEL_2 + [
    "list_signals", "wire_signal", "get_signal_connections",
    "list_assets", "get_asset_info",
]
_LEVEL_4 = _LEVEL_3 + [
    "run_tests", "run_tests_wait", "get_script_errors",
    "verify_after_change", "get_editor_mode", "get_project_path",
    "is_compiling", "validate_references", "get_material",
    "set_material_property", "create_resource", "import_asset",
    "get_test_run",
]

EFFORT_LEVELS: dict = {
    1: _LEVEL_1,
    2: _LEVEL_2,
    3: _LEVEL_3,
    4: _LEVEL_4,
    5: None,  # all tools
}

_current_effort: int = 5

# Always visible regardless of effort
_ALWAYS_VISIBLE = {"set_effort", "get_effort", "godot_help"}


def get_current_effort() -> int:
    return _current_effort


def is_tool_visible(tool_name: str) -> bool:
    if tool_name in _ALWAYS_VISIBLE:
        return True
    allowed = EFFORT_LEVELS.get(_current_effort)
    if allowed is None:
        return True
    return tool_name in allowed


async def set_effort(level: int) -> str:
    """Set effort level 1-5. Lower = fewer tools visible."""
    global _current_effort
    _current_effort = max(1, min(5, level))
    allowed = EFFORT_LEVELS.get(_current_effort)
    count = len(allowed) if allowed else "all"
    return f"ok effort={_current_effort} tools={count}"


async def get_effort() -> str:
    """Get the current effort level."""
    allowed = EFFORT_LEVELS.get(_current_effort)
    count = len(allowed) if allowed else "all"
    return f"effort={_current_effort} tools={count}"

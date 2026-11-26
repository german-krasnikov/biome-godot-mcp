"""TDD tests for P3 batch 1: 12 nice-to-have tools.

Covers: find_unused_resources, detect_circular_deps, scatter_nodes,
        click_button_by_text, click_control, monitor_properties,
        apply_template, shader_manage, navigation_bake, audio_bus,
        tilemap_edit, runtime_set_property.
"""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _bridge(response=None):
    b = MagicMock()
    b.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return b


# ── find_unused_resources ─────────────────────────────────────────────────────

class TestFindUnusedResources:
    async def test_sends_find_unused_resources_cmd(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "unused: res://old.tres"})
        m.register(b)
        await m.find_unused_resources()
        assert b.send.call_args[0][0] == "find_unused_resources"

    async def test_default_path_res(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.find_unused_resources()
        assert b.send.call_args[0][1]["path"] == "res://"

    async def test_forwards_custom_path(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.find_unused_resources("res://assets/")
        assert b.send.call_args[0][1]["path"] == "res://assets/"

    async def test_returns_data(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "unused: res://old.tres\nunused: res://unused.png"})
        m.register(b)
        result = await m.find_unused_resources()
        assert "unused" in result


# ── detect_circular_deps ──────────────────────────────────────────────────────

class TestDetectCircularDeps:
    async def test_calls_list_assets_for_scripts(self):
        from godot_mcp.tools import verify as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "res://A.gd\nres://B.gd"},
            {"ok": True, "data": "extends 'res://B.gd'"},
            {"ok": True, "data": ""},
        ])
        m.register(b)
        await m.detect_circular_deps()
        first_call = b.send.call_args_list[0]
        assert first_call[0][0] == "list_assets"

    async def test_reads_each_script(self):
        from godot_mcp.tools import verify as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "res://A.gd"},
            {"ok": True, "data": "extends Node"},
        ])
        m.register(b)
        await m.detect_circular_deps()
        cmds = [c[0][0] for c in b.send.call_args_list]
        assert "read_script" in cmds

    async def test_detects_no_cycle(self):
        from godot_mcp.tools import verify as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "res://A.gd\nres://B.gd"},
            {"ok": True, "data": "extends Node"},
            {"ok": True, "data": "extends Node"},
        ])
        m.register(b)
        result = await m.detect_circular_deps()
        assert "no cycle" in result.lower() or "0" in result

    async def test_reports_cycle(self):
        from godot_mcp.tools import verify as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "res://A.gd\nres://B.gd"},
            {"ok": True, "data": "extends 'res://B.gd'"},
            {"ok": True, "data": "extends 'res://A.gd'"},
        ])
        m.register(b)
        result = await m.detect_circular_deps()
        assert "cycle" in result.lower() or "circular" in result.lower()

    async def test_returns_string(self):
        from godot_mcp.tools import verify as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": ""},
        ])
        m.register(b)
        result = await m.detect_circular_deps()
        assert isinstance(result, str)


# ── scatter_nodes ─────────────────────────────────────────────────────────────

class TestScatterNodes:
    async def test_sends_scatter_nodes_cmd(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": "scattered: 5 nodes"})
        m.register(b)
        await m.scatter_nodes("Node3D", "/root", 5)
        assert b.send.call_args[0][0] == "scatter_nodes"

    async def test_forwards_type_and_parent(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scatter_nodes("Enemy", "/root/World", 3)
        args = b.send.call_args[0][1]
        assert args["type"] == "Enemy"
        assert args["parent"] == "/root/World"

    async def test_forwards_count(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scatter_nodes("Node3D", "/root", 10)
        assert b.send.call_args[0][1]["count"] == 10

    async def test_default_pattern_random(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scatter_nodes("Node3D", "/root", 5)
        assert b.send.call_args[0][1]["pattern"] == "random"

    async def test_default_spread(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scatter_nodes("Node3D", "/root", 5)
        assert b.send.call_args[0][1]["spread"] == 5.0

    async def test_forwards_custom_pattern(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scatter_nodes("Node3D", "/root", 4, pattern="grid")
        assert b.send.call_args[0][1]["pattern"] == "grid"

    async def test_returns_data(self):
        from godot_mcp.tools import nodes as m
        b = _bridge({"ok": True, "data": "scattered: 5 nodes at random positions"})
        m.register(b)
        result = await m.scatter_nodes("Node3D", "/root", 5)
        assert "scattered" in result or "5" in result


# ── click_button_by_text ──────────────────────────────────────────────────────

class TestClickButtonByText:
    async def test_sends_click_button_by_text_cmd(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "clicked: Start Game"})
        m.register(b)
        await m.click_button_by_text("Start Game")
        assert b.send.call_args[0][0] == "click_button_by_text"

    async def test_forwards_text(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.click_button_by_text("OK")
        assert b.send.call_args[0][1]["text"] == "OK"

    async def test_returns_data(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "clicked: OK"})
        m.register(b)
        result = await m.click_button_by_text("OK")
        assert "click" in result.lower() or "OK" in result


# ── click_control ─────────────────────────────────────────────────────────────

class TestClickControl:
    async def test_sends_click_control_cmd(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "clicked: /root/HUD/Button"})
        m.register(b)
        await m.click_control("/root/HUD/Button")
        assert b.send.call_args[0][0] == "click_control"

    async def test_forwards_path(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.click_control("/root/Menu/Play")
        assert b.send.call_args[0][1]["path"] == "/root/Menu/Play"

    async def test_returns_data(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "clicked: /root/Menu/Play"})
        m.register(b)
        result = await m.click_control("/root/Menu/Play")
        assert isinstance(result, str) and len(result) > 0


# ── monitor_properties ────────────────────────────────────────────────────────

class TestMonitorProperties:
    async def test_sends_monitor_properties_cmd(self):
        from godot_mcp.tools import inspect_tool as m
        b = _bridge({"ok": True, "data": "/root/Player|health: 100"})
        m.register(b)
        await m.monitor_properties("/root/Player|health")
        assert b.send.call_args[0][0] == "monitor_properties"

    async def test_forwards_paths_props(self):
        from godot_mcp.tools import inspect_tool as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.monitor_properties("/root/Player|health,/root/Enemy|position")
        assert b.send.call_args[0][1]["paths_props"] == "/root/Player|health,/root/Enemy|position"

    async def test_returns_data(self):
        from godot_mcp.tools import inspect_tool as m
        b = _bridge({"ok": True, "data": "/root/Player|health: 100\n/root/Enemy|position: (1, 2, 3)"})
        m.register(b)
        result = await m.monitor_properties("/root/Player|health")
        assert "health" in result or "100" in result


# ── apply_template ────────────────────────────────────────────────────────────

class TestApplyTemplate:
    async def test_returns_error_for_unknown_template(self):
        from godot_mcp.tools import templates as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.apply_template("nonexistent_template_xyz")
        assert "err" in result.lower() or "not found" in result.lower() or "unknown" in result.lower()

    async def test_returns_string(self):
        from godot_mcp.tools import templates as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.apply_template("any_name")
        assert isinstance(result, str)

    async def test_accepts_params(self):
        from godot_mcp.tools import templates as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.apply_template("any_name", params="key=value")
        assert isinstance(result, str)

    async def test_path_traversal_in_name_blocked(self):
        """Path traversal: template name with ../ must be rejected before filesystem access."""
        from godot_mcp.tools import templates as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.apply_template("../../../etc/passwd")
        assert "error" in result.lower() or "invalid" in result.lower()

    async def test_slash_in_name_blocked(self):
        """Slash in template name must be rejected."""
        from godot_mcp.tools import templates as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.apply_template("subdir/evil")
        assert "error" in result.lower() or "invalid" in result.lower()


# ── shader_manage ─────────────────────────────────────────────────────────────

class TestShaderManage:
    async def test_sends_shader_manage_cmd(self):
        from godot_mcp.tools import shaders as m
        b = _bridge({"ok": True, "data": "shader_type spatial;"})
        m.register(b)
        await m.shader_manage("res://shaders/test.gdshader")
        assert b.send.call_args[0][0] == "shader_manage"

    async def test_default_action_get(self):
        from godot_mcp.tools import shaders as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.shader_manage("res://shaders/test.gdshader")
        assert b.send.call_args[0][1]["action"] == "get"

    async def test_forwards_path(self):
        from godot_mcp.tools import shaders as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.shader_manage("res://shaders/glow.gdshader")
        assert b.send.call_args[0][1]["path"] == "res://shaders/glow.gdshader"

    async def test_forwards_create_action(self):
        from godot_mcp.tools import shaders as m
        b = _bridge({"ok": True, "data": "created"})
        m.register(b)
        await m.shader_manage("res://s.gdshader", action="create", content="shader_type spatial;")
        args = b.send.call_args[0][1]
        assert args["action"] == "create"
        assert args["content"] == "shader_type spatial;"

    async def test_returns_data(self):
        from godot_mcp.tools import shaders as m
        b = _bridge({"ok": True, "data": "shader_type spatial;\nvoid fragment() {}"})
        m.register(b)
        result = await m.shader_manage("res://shaders/test.gdshader")
        assert "shader" in result.lower()


# ── navigation_bake ───────────────────────────────────────────────────────────

class TestNavigationBake:
    async def test_sends_navigation_bake_cmd(self):
        from godot_mcp.tools import navigation as m
        b = _bridge({"ok": True, "data": "baked: /root/NavRegion"})
        m.register(b)
        await m.navigation_bake("/root/NavRegion")
        assert b.send.call_args[0][0] == "navigation_bake"

    async def test_forwards_path(self):
        from godot_mcp.tools import navigation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.navigation_bake("/root/World/NavRegion3D")
        assert b.send.call_args[0][1]["path"] == "/root/World/NavRegion3D"

    async def test_returns_data(self):
        from godot_mcp.tools import navigation as m
        b = _bridge({"ok": True, "data": "baked: ok"})
        m.register(b)
        result = await m.navigation_bake("/root/NavRegion")
        assert "baked" in result or "ok" in result.lower()


# ── audio_bus ─────────────────────────────────────────────────────────────────

class TestAudioBus:
    async def test_sends_audio_bus_cmd(self):
        from godot_mcp.tools import audio as m
        b = _bridge({"ok": True, "data": "Master\nMusic\nSFX"})
        m.register(b)
        await m.audio_bus()
        assert b.send.call_args[0][0] == "audio_bus"

    async def test_default_action_list(self):
        from godot_mcp.tools import audio as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.audio_bus()
        assert b.send.call_args[0][1]["action"] == "list"

    async def test_default_bus_empty(self):
        from godot_mcp.tools import audio as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.audio_bus()
        assert b.send.call_args[0][1]["bus"] == ""

    async def test_forwards_set_action(self):
        from godot_mcp.tools import audio as m
        b = _bridge({"ok": True, "data": "set volume: -6.0"})
        m.register(b)
        await m.audio_bus(action="set", bus="Music", volume_db=-6.0)
        args = b.send.call_args[0][1]
        assert args["action"] == "set"
        assert args["bus"] == "Music"
        assert args["volume_db"] == -6.0

    async def test_returns_data(self):
        from godot_mcp.tools import audio as m
        b = _bridge({"ok": True, "data": "Master\nMusic\nSFX"})
        m.register(b)
        result = await m.audio_bus()
        assert "Master" in result or "Music" in result


# ── tilemap_edit ──────────────────────────────────────────────────────────────

class TestTilemapEdit:
    async def test_sends_tilemap_edit_cmd(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": "source_id: 0 atlas: (0,0)"})
        m.register(b)
        await m.tilemap_edit("/root/TileMap")
        assert b.send.call_args[0][0] == "tilemap_edit"

    async def test_forwards_path(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.tilemap_edit("/root/World/TileMap")
        assert b.send.call_args[0][1]["path"] == "/root/World/TileMap"

    async def test_default_action_get(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.tilemap_edit("/root/TileMap")
        assert b.send.call_args[0][1]["action"] == "get"

    async def test_default_layer_zero(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.tilemap_edit("/root/TileMap")
        assert b.send.call_args[0][1]["layer"] == 0

    async def test_forwards_set_cell(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": "set cell: (3,2) source=1"})
        m.register(b)
        await m.tilemap_edit("/root/TileMap", action="set", x=3, y=2, source_id=1)
        args = b.send.call_args[0][1]
        assert args["action"] == "set"
        assert args["x"] == 3
        assert args["y"] == 2
        assert args["source_id"] == 1

    async def test_returns_data(self):
        from godot_mcp.tools import tilemap as m
        b = _bridge({"ok": True, "data": "source_id: 0 atlas: (0,0)"})
        m.register(b)
        result = await m.tilemap_edit("/root/TileMap")
        assert isinstance(result, str) and len(result) > 0


# ── runtime_set_property ──────────────────────────────────────────────────────

class TestRuntimeSetProperty:
    async def test_sends_runtime_set_property_cmd(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "set health=50"})
        m.register(b)
        await m.runtime_set_property("/root/Player", "health", "50")
        assert b.send.call_args[0][0] == "runtime_set_property"

    async def test_forwards_path(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.runtime_set_property("/root/Enemy", "speed", "10")
        assert b.send.call_args[0][1]["path"] == "/root/Enemy"

    async def test_forwards_prop(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.runtime_set_property("/root/Player", "speed", "5.0")
        assert b.send.call_args[0][1]["prop"] == "speed"

    async def test_forwards_value(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.runtime_set_property("/root/Player", "health", "100")
        assert b.send.call_args[0][1]["value"] == "100"

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "set health=100"})
        m.register(b)
        result = await m.runtime_set_property("/root/Player", "health", "100")
        assert "health" in result or "100" in result


# ── DSL registration ──────────────────────────────────────────────────────────

class TestDslRegistration:
    """Verify all 12 new P3 batch-1 tools exist in the generated catalog."""

    def test_new_tools_in_catalog(self):
        import importlib.util
        path = (
            Path(__file__).parent.parent
            / "server" / "src" / "godot_mcp" / "tools" / "_generated_catalog.py"
        )
        spec = importlib.util.spec_from_file_location("_cat", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        new_tools = {
            "find_unused_resources", "detect_circular_deps", "scatter_nodes",
            "click_button_by_text", "click_control", "monitor_properties",
            "apply_template", "shader_manage", "navigation_bake",
            "audio_bus", "tilemap_edit", "runtime_set_property",
        }
        for name in new_tools:
            assert name in mod.TOOL_CATALOG, f"{name} missing from TOOL_CATALOG"

    def test_pure_python_tools_not_in_router(self):
        """detect_circular_deps and apply_template are pure Python."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in ("detect_circular_deps", "apply_template"):
            assert f'"{name}"' not in text, f"{name} should not be in C# router"

    def test_forward_tools_in_router(self):
        """10 forwarded tools must be in router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in (
            "find_unused_resources", "scatter_nodes", "click_button_by_text",
            "click_control", "monitor_properties", "shader_manage",
            "navigation_bake", "audio_bus", "tilemap_edit", "runtime_set_property",
        ):
            assert f'"{name}"' in text, f"{name} missing from C# router"

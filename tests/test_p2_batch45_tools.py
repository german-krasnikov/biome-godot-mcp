"""TDD tests for P2 batches 4+5: final 12 P2 tools.

Covers: scan_scene, render_probe, debug_draw, script_patch, compare_screenshots,
        simulate_input, export_project, doctor_extended, ui_snapshot,
        batch_execute_atomic, runtime_get_property, get_project_statistics.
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


# ── scan_scene ────────────────────────────────────────────────────────────────

class TestScanScene:
    async def test_sends_scan_scene_cmd(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "orphan: /root/Orphan"})
        m.register(b)
        await m.scan_scene()
        assert b.send.call_args[0][0] == "scan_scene"

    async def test_sends_empty_args(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.scan_scene()
        assert b.send.call_args[0][1] == {}

    async def test_returns_data(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "scene_ok: no issues"})
        m.register(b)
        result = await m.scan_scene()
        assert "scene_ok" in result


# ── render_probe ──────────────────────────────────────────────────────────────

class TestRenderProbe:
    async def test_sends_render_probe_cmd(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "visible: True"})
        m.register(b)
        await m.render_probe("/root/Enemy")
        assert b.send.call_args[0][0] == "render_probe"

    async def test_forwards_path(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "visible: True"})
        m.register(b)
        await m.render_probe("/root/Camera")
        assert b.send.call_args[0][1]["path"] == "/root/Camera"

    async def test_returns_data(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "visible: False\nparent_hidden: True"})
        m.register(b)
        result = await m.render_probe("/root/Node")
        assert "visible" in result


# ── debug_draw ────────────────────────────────────────────────────────────────

class TestDebugDraw:
    async def test_sends_debug_draw_cmd(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "debug_draw: wireframe"})
        m.register(b)
        await m.debug_draw("wireframe")
        assert b.send.call_args[0][0] == "debug_draw"

    async def test_forwards_mode(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "debug_draw: overdraw"})
        m.register(b)
        await m.debug_draw("overdraw")
        assert b.send.call_args[0][1]["mode"] == "overdraw"

    async def test_default_mode_empty(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "debug_draw: normal"})
        m.register(b)
        await m.debug_draw()
        assert b.send.call_args[0][1]["mode"] == ""

    async def test_returns_data(self):
        from godot_mcp.tools import render as m
        b = _bridge({"ok": True, "data": "debug_draw: wireframe"})
        m.register(b)
        result = await m.debug_draw("wireframe")
        assert "debug_draw" in result


# ── script_patch ──────────────────────────────────────────────────────────────

class TestScriptPatch:
    async def test_rejects_non_res_path(self):
        from godot_mcp.tools import scripts as m
        b = _bridge({"ok": True, "data": "line1\nline2\nline3"})
        m.register(b)
        result = await m.script_patch("/not/res/path.gd", 1, 2, "new")
        assert result.startswith("err:")

    async def test_reads_then_writes(self):
        from godot_mcp.tools import scripts as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "line1\nline2\nline3"},
            {"ok": True, "data": "ok"},
        ])
        m.register(b)
        result = await m.script_patch("res://test.gd", 2, 2, "replaced")
        assert b.send.call_count == 2
        read_call = b.send.call_args_list[0]
        assert read_call[0][0] == "read_script"

    async def test_replaces_lines(self):
        from godot_mcp.tools import scripts as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "line1\nline2\nline3"},
            {"ok": True, "data": "ok"},
        ])
        m.register(b)
        await m.script_patch("res://test.gd", 2, 2, "replaced")
        write_call = b.send.call_args_list[1]
        assert write_call[0][0] == "write_script"
        content = write_call[0][1]["content"]
        assert "replaced" in content
        assert "line1" in content
        assert "line3" in content
        assert "line2" not in content

    async def test_returns_ok(self):
        from godot_mcp.tools import scripts as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "a\nb\nc"},
            {"ok": True, "data": "ok"},
        ])
        m.register(b)
        result = await m.script_patch("res://x.gd", 1, 2, "new")
        assert "ok" in result.lower()


# ── compare_screenshots ───────────────────────────────────────────────────────

class TestCompareScreenshots:
    async def test_no_bridge_needed(self):
        from godot_mcp.tools import screenshot_diff as m
        m.register(None)
        result = await m.compare_screenshots("aGVsbG8=", "aGVsbG8=")
        assert result != ""

    async def test_identical_images_high_similarity(self):
        import base64
        from godot_mcp.tools import screenshot_diff as m
        data = base64.b64encode(b"fake_png_bytes" * 10).decode()
        result = await m.compare_screenshots(data, data)
        assert "100%" in result or "identical" in result.lower()

    async def test_different_sizes_reported(self):
        import base64
        from godot_mcp.tools import screenshot_diff as m
        a = base64.b64encode(b"short").decode()
        b = base64.b64encode(b"much_longer_data_here_xxxx").decode()
        result = await m.compare_screenshots(a, b)
        assert "size" in result.lower() or "differ" in result.lower()

    async def test_returns_summary_string(self):
        import base64
        from godot_mcp.tools import screenshot_diff as m
        a = base64.b64encode(b"abc").decode()
        result = await m.compare_screenshots(a, a)
        assert isinstance(result, str)
        assert len(result) > 0


# ── simulate_input ────────────────────────────────────────────────────────────

class TestSimulateInput:
    async def test_sends_simulate_input_cmd(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "action pressed: jump"})
        m.register(b)
        await m.simulate_input("jump")
        assert b.send.call_args[0][0] == "simulate_input"

    async def test_forwards_action(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.simulate_input("fire")
        assert b.send.call_args[0][1]["action"] == "fire"

    async def test_default_pressed_true(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.simulate_input("jump")
        assert b.send.call_args[0][1]["pressed"] is True

    async def test_forwards_pressed_false(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.simulate_input("jump", pressed=False)
        assert b.send.call_args[0][1]["pressed"] is False

    async def test_default_strength_1(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.simulate_input("move")
        assert b.send.call_args[0][1]["strength"] == 1.0

    async def test_forwards_strength(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.simulate_input("move", strength=0.5)
        assert b.send.call_args[0][1]["strength"] == 0.5

    async def test_returns_data(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "action pressed: jump"})
        m.register(b)
        result = await m.simulate_input("jump")
        assert "jump" in result


# ── export_project ────────────────────────────────────────────────────────────

class TestExportProject:
    async def test_sends_export_project_cmd(self):
        from godot_mcp.tools import export as m
        b = _bridge({"ok": True, "data": "Linux/X11\nWindows Desktop"})
        m.register(b)
        await m.export_project()
        assert b.send.call_args[0][0] == "export_project"

    async def test_default_args_empty(self):
        from godot_mcp.tools import export as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.export_project()
        args = b.send.call_args[0][1]
        assert args["preset"] == ""
        assert args["path"] == ""

    async def test_forwards_preset_and_path(self):
        from godot_mcp.tools import export as m
        b = _bridge({"ok": True, "data": "exported to /builds/game.exe"})
        m.register(b)
        await m.export_project(preset="Windows Desktop", path="/builds/game.exe")
        args = b.send.call_args[0][1]
        assert args["preset"] == "Windows Desktop"
        assert args["path"] == "/builds/game.exe"

    async def test_returns_data(self):
        from godot_mcp.tools import export as m
        b = _bridge({"ok": True, "data": "Linux/X11\nWindows Desktop\nmacOS"})
        m.register(b)
        result = await m.export_project()
        assert "Linux" in result or "Windows" in result or "macOS" in result


# ── doctor_extended ───────────────────────────────────────────────────────────

class TestDoctorExtended:
    async def test_calls_multiple_bridge_commands(self):
        from godot_mcp.tools import doctor as m
        b = MagicMock()
        b.send = AsyncMock(return_value={"ok": True, "data": "ok"})
        m.register(b)
        await m.doctor_extended()
        assert b.send.call_count >= 2

    async def test_returns_combined_string(self):
        from godot_mcp.tools import doctor as m
        b = MagicMock()
        b.send = AsyncMock(return_value={"ok": True, "data": "value"})
        m.register(b)
        result = await m.doctor_extended()
        assert isinstance(result, str)
        assert len(result) > 0

    async def test_includes_scene_tree_info(self):
        from godot_mcp.tools import doctor as m
        b = MagicMock()

        async def _side(cmd, _args):
            if cmd == "get_scene_tree":
                return {"ok": True, "data": "root [Node3D]"}
            return {"ok": True, "data": "ok"}

        b.send = AsyncMock(side_effect=_side)
        m.register(b)
        result = await m.doctor_extended()
        assert "scene" in result.lower() or "root" in result.lower()


# ── ui_snapshot ───────────────────────────────────────────────────────────────

class TestUISnapshot:
    async def test_sends_ui_snapshot_cmd(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "Label [Label] rect=(0,0,100,20)"})
        m.register(b)
        await m.ui_snapshot()
        assert b.send.call_args[0][0] == "ui_snapshot"

    async def test_default_path_empty(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.ui_snapshot()
        assert b.send.call_args[0][1]["path"] == ""

    async def test_forwards_path(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.ui_snapshot("/root/HUD")
        assert b.send.call_args[0][1]["path"] == "/root/HUD"

    async def test_returns_data(self):
        from godot_mcp.tools import ui as m
        b = _bridge({"ok": True, "data": "HUD [CanvasLayer]\n  Label [Label] rect=(0,0,200,20)"})
        m.register(b)
        result = await m.ui_snapshot()
        assert "HUD" in result or "Label" in result


# ── batch_execute_atomic ──────────────────────────────────────────────────────

class TestBatchExecuteAtomic:
    async def test_sends_batch_execute_atomic_cmd(self):
        from godot_mcp.tools import batch as m
        b = _bridge({"ok": True, "data": "[1] ok:done\n[2] ok:done"})
        m.register(b)
        await m.batch_execute_atomic("create_node,delete_node")
        assert b.send.call_args[0][0] == "batch_execute_atomic"

    async def test_forwards_ops(self):
        from godot_mcp.tools import batch as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.batch_execute_atomic('["get_scene_tree","set_transform"]')
        assert b.send.call_args[0][1]["ops"] == "get_scene_tree,move_node_transform"

    async def test_returns_data(self):
        from godot_mcp.tools import batch as m
        b = _bridge({"ok": True, "data": "[1] ok:created\n[2] ok:moved"})
        m.register(b)
        result = await m.batch_execute_atomic("create_node,set_transform")
        assert "[1]" in result or "created" in result


# ── runtime_get_property ──────────────────────────────────────────────────────

class TestRuntimeGetProperty:
    async def test_sends_runtime_get_property_cmd(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "health: 100"})
        m.register(b)
        await m.runtime_get_property("/root/Player", "health")
        assert b.send.call_args[0][0] == "runtime_get_property"

    async def test_forwards_path(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "health: 50"})
        m.register(b)
        await m.runtime_get_property("/root/Enemy", "health")
        assert b.send.call_args[0][1]["path"] == "/root/Enemy"

    async def test_forwards_prop(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "speed: 5.0"})
        m.register(b)
        await m.runtime_get_property("/root/Player", "speed")
        assert b.send.call_args[0][1]["prop"] == "speed"

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "position: (1, 2, 3)"})
        m.register(b)
        result = await m.runtime_get_property("/root/Player", "position")
        assert "position" in result


# ── get_project_statistics ────────────────────────────────────────────────────

class TestGetProjectStatistics:
    async def test_sends_get_project_statistics_cmd(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "scenes: 10\nscripts: 25"})
        m.register(b)
        await m.get_project_statistics()
        assert b.send.call_args[0][0] == "get_project_statistics"

    async def test_sends_empty_args(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.get_project_statistics()
        assert b.send.call_args[0][1] == {}

    async def test_returns_data(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "scenes: 10\nscripts: 25\nresources: 42"})
        m.register(b)
        result = await m.get_project_statistics()
        assert "scenes" in result or "scripts" in result


# ── DSL registration ──────────────────────────────────────────────────────────

class TestDslRegistration:
    """Verify all 12 new batch-4/5 tools exist in the generated catalog."""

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
            "scan_scene", "render_probe", "debug_draw", "script_patch",
            "compare_screenshots", "simulate_input", "export_project",
            "doctor_extended", "ui_snapshot", "execute_batch_atomic",
            "runtime_get_property", "get_project_statistics",
        }
        for name in new_tools:
            assert name in mod.TOOL_CATALOG, f"{name} missing from TOOL_CATALOG"

    def test_pure_python_tools_not_in_router(self):
        """script_patch, compare_screenshots, doctor_extended are pure Python."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in ("script_patch", "compare_screenshots", "doctor_extended"):
            assert f'"{name}"' not in text, f"{name} should not be in C# router"

    def test_forward_tools_in_router(self):
        """9 forwarded tools must be in router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in (
            "scan_scene", "render_probe", "debug_draw", "simulate_input",
            "export_project", "ui_snapshot", "batch_execute_atomic",
            "runtime_get_property", "get_project_statistics",
        ):
            assert f'"{name}"' in text, f"{name} missing from C# router"

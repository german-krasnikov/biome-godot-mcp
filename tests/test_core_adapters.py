"""Tests for core ABC adapters — verify bridge.send calls."""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# ── SceneAdapter ──────────────────────────────────────────────────────────────

class TestSceneAdapter:
    async def test_get_tree(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.get_tree(depth=5)
        b.send.assert_called_once_with("get_scene_tree", {"depth": 5})

    async def test_find_nodes(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.find_nodes("Player*")
        b.send.assert_called_once_with("find_nodes", {"pattern": "Player*"})

    async def test_create_node(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.create_node("Node3D", "MyNode", "/root")
        b.send.assert_called_once_with("create_node", {"type": "Node3D", "parent": "/root", "name": "MyNode"})

    async def test_delete_node(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.delete_node("/root/Player")
        b.send.assert_called_once_with("delete_node", {"path": "/root/Player"})

    async def test_open_scene(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.open_scene("res://main.tscn")
        b.send.assert_called_once_with("open_scene", {"path": "res://main.tscn"})

    async def test_save_scene(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _make_bridge()
        a = GodotSceneAdapter(b)
        await a.save_scene()
        b.send.assert_called_once_with("save_scene", {})


# ── PropertyAdapter ───────────────────────────────────────────────────────────

class TestPropertyAdapter:
    async def test_get_properties(self):
        from godot_mcp.adapters.property_adapter import GodotPropertyAdapter
        b = _make_bridge()
        a = GodotPropertyAdapter(b)
        await a.get_properties("/root/Player")
        b.send.assert_called_once_with("get_node_properties", {"path": "/root/Player"})

    async def test_set_property(self):
        from godot_mcp.adapters.property_adapter import GodotPropertyAdapter
        b = _make_bridge()
        a = GodotPropertyAdapter(b)
        await a.set_property("/root/Player", "health", 100)
        b.send.assert_called_once_with("set_property", {"path": "/root/Player", "prop": "health", "value": "100"})


# ── ConsoleAdapter ────────────────────────────────────────────────────────────

class TestConsoleAdapter:
    async def test_get_logs(self):
        from godot_mcp.adapters.console_adapter import GodotConsoleAdapter
        b = _make_bridge()
        a = GodotConsoleAdapter(b)
        await a.get_logs(count=20)
        b.send.assert_called_once_with("get_console", {"count": 20})

    async def test_mark(self):
        from godot_mcp.adapters.console_adapter import GodotConsoleAdapter
        b = _make_bridge()
        a = GodotConsoleAdapter(b)
        mark = await a.mark()
        assert mark.startswith("mark:")

    async def test_get_since(self):
        from godot_mcp.adapters.console_adapter import GodotConsoleAdapter
        b = _make_bridge()
        a = GodotConsoleAdapter(b)
        await a.get_since("mark:1234567890.0")
        b.send.assert_called_once()
        assert b.send.call_args[0][0] == "get_console_since"


# ── ViewportAdapter ───────────────────────────────────────────────────────────

class TestViewportAdapter:
    async def test_screenshot(self):
        from godot_mcp.adapters.viewport_adapter import GodotViewportAdapter
        b = _make_bridge({"ok": True, "data": "AAAA"})  # base64
        a = GodotViewportAdapter(b)
        result = await a.screenshot()
        b.send.assert_called_once_with("screenshot", {})
        assert isinstance(result, bytes)

    async def test_screenshot_game(self):
        from godot_mcp.adapters.viewport_adapter import GodotViewportAdapter
        b = _make_bridge({"ok": True, "data": "AAAA"})
        a = GodotViewportAdapter(b)
        result = await a.screenshot_game()
        b.send.assert_called_once_with("screenshot_game", {})
        assert isinstance(result, bytes)


# ── CompileAdapter ────────────────────────────────────────────────────────────

class TestCompileAdapter:
    async def test_get_errors(self):
        from godot_mcp.adapters.compile_adapter import GodotCompileAdapter
        b = _make_bridge()
        a = GodotCompileAdapter(b)
        await a.get_errors()
        b.send.assert_called_once_with("get_script_errors", {"path": ""})

    async def test_sync(self):
        from godot_mcp.adapters.compile_adapter import GodotCompileAdapter
        b = _make_bridge()
        a = GodotCompileAdapter(b)
        await a.sync()
        b.send.assert_called_once_with("build_csharp", {})


# ── PlayModeAdapter ───────────────────────────────────────────────────────────

class TestPlayModeAdapter:
    async def test_enter(self):
        from godot_mcp.adapters.playmode_adapter import GodotPlayModeAdapter
        b = _make_bridge()
        a = GodotPlayModeAdapter(b)
        await a.enter()
        b.send.assert_called_once_with("play_scene", {"scene_path": ""})

    async def test_exit(self):
        from godot_mcp.adapters.playmode_adapter import GodotPlayModeAdapter
        b = _make_bridge()
        a = GodotPlayModeAdapter(b)
        await a.exit()
        b.send.assert_called_once_with("stop_scene", {})

    async def test_get_state(self):
        from godot_mcp.adapters.playmode_adapter import GodotPlayModeAdapter
        b = _make_bridge({"ok": True, "data": "playing"})
        a = GodotPlayModeAdapter(b)
        state = await a.get_state()
        assert state == "playing"


# ── SignalAdapter ─────────────────────────────────────────────────────────────

class TestSignalAdapter:
    async def test_list_signals(self):
        from godot_mcp.adapters.signal_adapter import GodotSignalAdapter
        b = _make_bridge()
        a = GodotSignalAdapter(b)
        await a.list_signals("/root/Button")
        b.send.assert_called_once_with("list_signals", {"path": "/root/Button"})

    async def test_connect_signal(self):
        from godot_mcp.adapters.signal_adapter import GodotSignalAdapter
        b = _make_bridge()
        a = GodotSignalAdapter(b)
        await a.connect_signal("/root/Btn", "pressed", "/root/Handler", "on_pressed")
        b.send.assert_called_once_with("wire_signal", {
            "path": "/root/Btn", "signal": "pressed",
            "target_path": "/root/Handler", "target_method": "on_pressed",
        })

    async def test_disconnect_signal(self):
        from godot_mcp.adapters.signal_adapter import GodotSignalAdapter
        b = _make_bridge()
        a = GodotSignalAdapter(b)
        await a.disconnect_signal("/root/Btn", "pressed", "/root/Handler", "on_pressed")
        b.send.assert_called_once_with("disconnect_signal", {
            "path": "/root/Btn", "signal_name": "pressed",
            "target_path": "/root/Handler", "target_method": "on_pressed",
        })


# ── NodeOpsAdapter ────────────────────────────────────────────────────────────

class TestNodeOpsAdapter:
    async def test_rename(self):
        from godot_mcp.adapters.node_ops_adapter import GodotNodeOpsAdapter
        b = _make_bridge()
        a = GodotNodeOpsAdapter(b)
        await a.rename("/root/Old", "New")
        b.send.assert_called_once_with("rename_node", {"path": "/root/Old", "new_name": "New"})

    async def test_duplicate(self):
        from godot_mcp.adapters.node_ops_adapter import GodotNodeOpsAdapter
        b = _make_bridge()
        a = GodotNodeOpsAdapter(b)
        await a.duplicate("/root/Node", "Copy")
        b.send.assert_called_once_with("duplicate_node", {"path": "/root/Node", "new_name": "Copy"})

    async def test_describe(self):
        from godot_mcp.adapters.node_ops_adapter import GodotNodeOpsAdapter
        b = _make_bridge()
        a = GodotNodeOpsAdapter(b)
        await a.describe("/root/Player")
        b.send.assert_called_once_with("describe_node", {"path": "/root/Player"})

    async def test_call_method(self):
        from godot_mcp.adapters.node_ops_adapter import GodotNodeOpsAdapter
        b = _make_bridge()
        a = GodotNodeOpsAdapter(b)
        await a.call_method("/root/Player", "take_damage", [10])
        b.send.assert_called_once_with("call_method", {"path": "/root/Player", "method": "take_damage", "args": "10"})


# ── FilesystemAdapter ─────────────────────────────────────────────────────────

class TestFilesystemAdapter:
    async def test_read_file(self):
        from godot_mcp.adapters.filesystem_adapter import GodotFilesystemAdapter
        b = _make_bridge({"ok": True, "data": "extends Node"})
        a = GodotFilesystemAdapter(b)
        result = await a.read_file("res://main.gd")
        assert result == "extends Node"

    async def test_list_dir(self):
        from godot_mcp.adapters.filesystem_adapter import GodotFilesystemAdapter
        b = _make_bridge()
        a = GodotFilesystemAdapter(b)
        await a.list_dir("res://")
        b.send.assert_called_once_with("list_dir", {"path": "res://"})

    async def test_search_files(self):
        from godot_mcp.adapters.filesystem_adapter import GodotFilesystemAdapter
        b = _make_bridge({"ok": True, "data": "res://main.gd\nres://player.gd"})
        a = GodotFilesystemAdapter(b)
        result = await a.search_files("*.gd")
        assert len(result) == 2


# ── ProjectSettingsAdapter ────────────────────────────────────────────────────

class TestProjectSettingsAdapter:
    async def test_get_setting(self):
        from godot_mcp.adapters.project_settings_adapter import GodotProjectSettingsAdapter
        b = _make_bridge({"ok": True, "data": "My Game"})
        a = GodotProjectSettingsAdapter(b)
        result = await a.get_setting("application/config/name")
        assert result == "My Game"

    async def test_set_setting(self):
        from godot_mcp.adapters.project_settings_adapter import GodotProjectSettingsAdapter
        b = _make_bridge()
        a = GodotProjectSettingsAdapter(b)
        await a.set_setting("application/config/name", "New Name")
        b.send.assert_called_once_with("set_project_setting", {"key": "application/config/name", "value": "New Name"})


# ── EditorOpsAdapter ──────────────────────────────────────────────────────────

class TestEditorOpsAdapter:
    async def test_undo(self):
        from godot_mcp.adapters.editor_ops_adapter import GodotEditorOpsAdapter
        b = _make_bridge()
        a = GodotEditorOpsAdapter(b)
        await a.undo()
        b.send.assert_called_once_with("undo_last", {})

    async def test_select_node(self):
        from godot_mcp.adapters.editor_ops_adapter import GodotEditorOpsAdapter
        b = _make_bridge()
        a = GodotEditorOpsAdapter(b)
        await a.select_node("/root/Player")
        b.send.assert_called_once_with("select_node", {"path": "/root/Player"})

    async def test_describe_class(self):
        from godot_mcp.adapters.editor_ops_adapter import GodotEditorOpsAdapter
        b = _make_bridge()
        a = GodotEditorOpsAdapter(b)
        await a.describe_class("Node3D")
        b.send.assert_called_once_with("describe_class", {"class_name": "Node3D"})


# ── TransformAdapter ─────────────────────────────────────────────────────────

class TestTransformAdapter:
    async def test_set_transform(self):
        from godot_mcp.adapters.transform_adapter import GodotTransformAdapter
        b = _make_bridge()
        a = GodotTransformAdapter(b)
        await a.set_transform("/root/Player", position=[1.0, 2.0, 3.0])
        b.send.assert_called_once_with("move_node_transform", {"path": "/root/Player", "position": "1.0,2.0,3.0"})

    async def test_get_spatial_context(self):
        from godot_mcp.adapters.transform_adapter import GodotTransformAdapter
        b = _make_bridge()
        a = GodotTransformAdapter(b)
        await a.get_spatial_context("/root/Player")
        b.send.assert_called_once_with("get_spatial_context", {"path": "/root/Player"})


# ── MaterialAdapter ──────────────────────────────────────────────────────────

class TestMaterialAdapter:
    async def test_create_material(self):
        from godot_mcp.adapters.material_adapter import GodotMaterialAdapter
        b = _make_bridge()
        a = GodotMaterialAdapter(b)
        await a.create_material("res://mat.tres", "StandardMaterial3D")
        b.send.assert_called_once_with("create_material", {"path": "res://mat.tres", "shader": "StandardMaterial3D"})

    async def test_assign_material(self):
        from godot_mcp.adapters.material_adapter import GodotMaterialAdapter
        b = _make_bridge()
        a = GodotMaterialAdapter(b)
        await a.assign_material("/root/Mesh", "res://mat.tres", slot=0)
        b.send.assert_called_once_with("assign_material", {"path": "/root/Mesh", "material": "res://mat.tres", "slot": 0})


# ── AnimationAdapter ─────────────────────────────────────────────────────────

class TestAnimationAdapter:
    async def test_play_animation(self):
        from godot_mcp.adapters.animation_adapter import GodotAnimationAdapter
        b = _make_bridge()
        a = GodotAnimationAdapter(b)
        await a.play_animation("/root/Player", "walk")
        b.send.assert_called_once_with("play_animation", {"path": "/root/Player", "name": "walk", "speed": 1.0})

    async def test_stop_animation(self):
        from godot_mcp.adapters.animation_adapter import GodotAnimationAdapter
        b = _make_bridge()
        a = GodotAnimationAdapter(b)
        await a.stop_animation("/root/Player")
        b.send.assert_called_once_with("stop_animation", {"path": "/root/Player"})


# ── VFXAdapter ────────────────────────────────────────────────────────────────

class TestVFXAdapter:
    async def test_play_particles(self):
        from godot_mcp.adapters.vfx_adapter import GodotVFXAdapter
        b = _make_bridge()
        a = GodotVFXAdapter(b)
        await a.play_particles("/root/Particles")
        b.send.assert_called_once_with("play_vfx", {"path": "/root/Particles"})

    async def test_stop_particles(self):
        from godot_mcp.adapters.vfx_adapter import GodotVFXAdapter
        b = _make_bridge()
        a = GodotVFXAdapter(b)
        await a.stop_particles("/root/Particles")
        b.send.assert_called_once_with("stop_vfx", {"path": "/root/Particles"})


# ── TimelineAdapter ──────────────────────────────────────────────────────────

class TestTimelineAdapter:
    async def test_play_timeline(self):
        from godot_mcp.adapters.timeline_adapter import GodotTimelineAdapter
        b = _make_bridge()
        a = GodotTimelineAdapter(b)
        await a.play_timeline("/root/AnimPlayer")
        b.send.assert_called_once_with("play_timeline", {"path": "/root/AnimPlayer", "animation": "", "from_time": 0.0})

    async def test_stop_timeline(self):
        from godot_mcp.adapters.timeline_adapter import GodotTimelineAdapter
        b = _make_bridge()
        a = GodotTimelineAdapter(b)
        await a.stop_timeline("/root/AnimPlayer")
        b.send.assert_called_once_with("stop_timeline", {"path": "/root/AnimPlayer"})

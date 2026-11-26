"""TDD tests for instance_scene, open_scene, save_scene tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestInstanceScene:
    async def test_sends_instance_scene_cmd(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "instanced"})
        m.register(bridge)
        await m.instance_scene(scene_path="res://enemy.tscn", parent="/root")
        assert bridge.send.call_args[0][0] == "instance_scene"

    async def test_forwards_scene_path_and_parent(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "instanced"})
        m.register(bridge)
        await m.instance_scene(scene_path="res://enemy.tscn", parent="/root")
        a = bridge.send.call_args[0][1]
        assert a["scene_path"] == "res://enemy.tscn"
        assert a["parent"] == "/root"

    async def test_forwards_optional_name(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "instanced"})
        m.register(bridge)
        await m.instance_scene(scene_path="res://enemy.tscn", parent="/root", name="Boss")
        a = bridge.send.call_args[0][1]
        assert a["name"] == "Boss"

    async def test_name_defaults_empty(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "instanced"})
        m.register(bridge)
        await m.instance_scene(scene_path="res://enemy.tscn", parent="/root")
        a = bridge.send.call_args[0][1]
        assert a.get("name", "") == ""


class TestOpenScene:
    async def test_sends_open_scene_cmd(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "opened"})
        m.register(bridge)
        await m.open_scene(path="res://main.tscn")
        assert bridge.send.call_args[0][0] == "open_scene"

    async def test_forwards_path(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "opened"})
        m.register(bridge)
        await m.open_scene(path="res://main.tscn")
        assert bridge.send.call_args[0][1]["path"] == "res://main.tscn"

    async def test_returns_data(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "opened: res://main.tscn"})
        m.register(bridge)
        result = await m.open_scene(path="res://main.tscn")
        assert "opened" in result


class TestSaveScene:
    async def test_sends_save_scene_cmd(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "saved"})
        m.register(bridge)
        await m.save_scene()
        assert bridge.send.call_args[0][0] == "save_scene"

    async def test_returns_data(self):
        from godot_mcp.tools import scene_ops as m
        bridge = _make_bridge({"ok": True, "data": "saved"})
        m.register(bridge)
        result = await m.save_scene()
        assert result == "saved"

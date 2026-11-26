"""TDD tests for play_scene and stop_scene tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestPlayScene:
    async def test_sends_play_scene_cmd(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "playing"})
        m.register(bridge)
        await m.play_scene()
        assert bridge.send.call_args[0][0] == "play_scene"

    async def test_scene_path_defaults_empty(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "playing"})
        m.register(bridge)
        await m.play_scene()
        a = bridge.send.call_args[0][1]
        assert a.get("scene_path", "") == ""

    async def test_forwards_custom_scene_path(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "playing"})
        m.register(bridge)
        await m.play_scene(scene_path="res://level2.tscn")
        a = bridge.send.call_args[0][1]
        assert a["scene_path"] == "res://level2.tscn"

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "playing: res://main.tscn"})
        m.register(bridge)
        result = await m.play_scene()
        assert "playing" in result


class TestStopScene:
    async def test_sends_stop_scene_cmd(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "stopped"})
        m.register(bridge)
        await m.stop_scene()
        assert bridge.send.call_args[0][0] == "stop_scene"

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "stopped"})
        m.register(bridge)
        result = await m.stop_scene()
        assert result == "stopped"


class TestGetPlayState:
    async def test_sends_get_play_state_cmd(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "stopped"})
        m.register(bridge)
        await m.get_play_state()
        assert bridge.send.call_args[0][0] == "get_play_state"

    async def test_returns_stopped(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "stopped"})
        m.register(bridge)
        result = await m.get_play_state()
        assert result == "stopped"

    async def test_returns_playing(self):
        from godot_mcp.tools import play as m
        bridge = _make_bridge({"ok": True, "data": "playing"})
        m.register(bridge)
        result = await m.get_play_state()
        assert result == "playing"

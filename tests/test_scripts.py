"""TDD tests for read_script, write_script, attach_script tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestReadScript:
    async def test_sends_read_script_cmd(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "extends Node"})
        m.register(bridge)
        await m.read_script(path="res://enemy.gd")
        assert bridge.send.call_args[0][0] == "read_script"

    async def test_forwards_path(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "extends Node"})
        m.register(bridge)
        await m.read_script(path="res://enemy.gd")
        assert bridge.send.call_args[0][1]["path"] == "res://enemy.gd"

    async def test_returns_script_content(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "extends Node\n\nfunc _ready():\n\tpass"})
        m.register(bridge)
        result = await m.read_script(path="res://enemy.gd")
        assert "extends Node" in result


class TestWriteScript:
    async def test_sends_write_script_cmd(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "written"})
        m.register(bridge)
        await m.write_script(path="res://new.gd", content="extends Node")
        assert bridge.send.call_args[0][0] == "write_script"

    async def test_forwards_path_and_content(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "written"})
        m.register(bridge)
        await m.write_script(path="res://new.gd", content="extends Node")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "res://new.gd"
        assert a["content"] == "extends Node"

    async def test_returns_data(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "written: res://new.gd"})
        m.register(bridge)
        result = await m.write_script(path="res://new.gd", content="extends Node")
        assert "written" in result


class TestValidateScript:
    async def test_sends_validate_script_cmd(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.validate_script(path="res://enemy.gd")
        assert bridge.send.call_args[0][0] == "validate_script"

    async def test_forwards_path(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.validate_script(path="res://enemy.gd")
        assert bridge.send.call_args[0][1]["path"] == "res://enemy.gd"

    async def test_returns_ok_on_valid_script(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "ok: res://enemy.gd"})
        m.register(bridge)
        result = await m.validate_script(path="res://enemy.gd")
        assert "ok" in result

    async def test_returns_errors_on_invalid_script(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "error: unexpected token"})
        m.register(bridge)
        result = await m.validate_script(path="res://broken.gd")
        assert "error" in result


class TestAttachScript:
    async def test_sends_attach_script_cmd(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "attached"})
        m.register(bridge)
        await m.attach_script(node_path="/root/Enemy", script_path="res://enemy.gd")
        assert bridge.send.call_args[0][0] == "attach_script"

    async def test_forwards_node_path_and_script_path(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "attached"})
        m.register(bridge)
        await m.attach_script(node_path="/root/Enemy", script_path="res://enemy.gd")
        a = bridge.send.call_args[0][1]
        assert a["node_path"] == "/root/Enemy"
        assert a["script_path"] == "res://enemy.gd"

    async def test_returns_data(self):
        from godot_mcp.tools import scripts as m
        bridge = _make_bridge({"ok": True, "data": "attached script to /root/Enemy"})
        m.register(bridge)
        result = await m.attach_script(node_path="/root/Enemy", script_path="res://enemy.gd")
        assert "attached" in result

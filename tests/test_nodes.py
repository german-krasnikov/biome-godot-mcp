"""TDD tests for rename_node, reparent_node, duplicate_node tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestRenameNode:
    async def test_sends_rename_node_cmd(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "renamed"})
        m.register(bridge)
        await m.rename_node(path="/root/Enemy", new_name="Boss")
        assert bridge.send.call_args[0][0] == "rename_node"

    async def test_forwards_path_and_new_name(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "renamed"})
        m.register(bridge)
        await m.rename_node(path="/root/Enemy", new_name="Boss")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Enemy"
        assert a["new_name"] == "Boss"

    async def test_returns_data(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "renamed: Boss"})
        m.register(bridge)
        result = await m.rename_node(path="/root/Enemy", new_name="Boss")
        assert result == "renamed: Boss"


class TestReparentNode:
    async def test_sends_reparent_node_cmd(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "reparented"})
        m.register(bridge)
        await m.reparent_node(path="/root/Enemy", new_parent="/root/Group")
        assert bridge.send.call_args[0][0] == "reparent_node"

    async def test_forwards_path_and_new_parent(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "reparented"})
        m.register(bridge)
        await m.reparent_node(path="/root/Enemy", new_parent="/root/Group")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Enemy"
        assert a["new_parent"] == "/root/Group"

    async def test_returns_data(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "reparented to /root/Group"})
        m.register(bridge)
        result = await m.reparent_node(path="/root/Enemy", new_parent="/root/Group")
        assert "reparented" in result


class TestCallMethod:
    async def test_sends_call_method_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "null"})
        m.register(bridge)
        await m.call_method(path="/root/Enemy", method="take_damage")
        assert bridge.send.call_args[0][0] == "call_method"

    async def test_forwards_path_and_method(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "null"})
        m.register(bridge)
        await m.call_method(path="/root/Enemy", method="take_damage")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Enemy"
        assert a["method"] == "take_damage"

    async def test_forwards_args_string(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "null"})
        m.register(bridge)
        await m.call_method(path="/root/Enemy", method="take_damage", args="10")
        assert bridge.send.call_args[0][1]["args"] == "10"

    async def test_args_defaults_empty(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "null"})
        m.register(bridge)
        await m.call_method(path="/root/Enemy", method="die")
        assert bridge.send.call_args[0][1].get("args", "") == ""

    async def test_returns_data(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "42"})
        m.register(bridge)
        result = await m.call_method(path="/root/Enemy", method="get_health")
        assert result == "42"


class TestDuplicateNode:
    async def test_sends_duplicate_node_cmd(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "duplicated"})
        m.register(bridge)
        await m.duplicate_node(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "duplicate_node"

    async def test_forwards_path(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "duplicated"})
        m.register(bridge)
        await m.duplicate_node(path="/root/Enemy")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Enemy"

    async def test_forwards_optional_new_name(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "duplicated"})
        m.register(bridge)
        await m.duplicate_node(path="/root/Enemy", new_name="EnemyCopy")
        a = bridge.send.call_args[0][1]
        assert a["new_name"] == "EnemyCopy"

    async def test_new_name_defaults_empty(self):
        from godot_mcp.tools import nodes as m
        bridge = _make_bridge({"ok": True, "data": "duplicated"})
        m.register(bridge)
        await m.duplicate_node(path="/root/Enemy")
        a = bridge.send.call_args[0][1]
        assert a.get("new_name", "") == ""

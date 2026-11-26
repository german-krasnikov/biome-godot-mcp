"""TDD tests for P2 batch-1: get_selection and select_node tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestGetSelection:
    async def test_sends_get_selection_cmd(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "/root/Enemy"})
        m.register(bridge)
        await m.get_selection()
        assert bridge.send.call_args[0][0] == "get_selection"

    async def test_sends_empty_args(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_selection()
        args = bridge.send.call_args[0][1]
        assert args == {}

    async def test_returns_data(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "/root/Enemy\n/root/Player"})
        m.register(bridge)
        result = await m.get_selection()
        assert result == "/root/Enemy\n/root/Player"

    async def test_returns_empty_when_nothing_selected(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "(nothing selected)"})
        m.register(bridge)
        result = await m.get_selection()
        assert result == "(nothing selected)"


class TestSelectNode:
    async def test_sends_select_node_cmd(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "selected: /root/Enemy"})
        m.register(bridge)
        await m.select_node(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "select_node"

    async def test_forwards_path(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "selected: /root/Enemy"})
        m.register(bridge)
        await m.select_node(path="/root/Enemy")
        args = bridge.send.call_args[0][1]
        assert args["path"] == "/root/Enemy"

    async def test_returns_data(self):
        from godot_mcp.tools import selection as m
        bridge = _make_bridge({"ok": True, "data": "selected: /root/Enemy"})
        m.register(bridge)
        result = await m.select_node(path="/root/Enemy")
        assert result == "selected: /root/Enemy"

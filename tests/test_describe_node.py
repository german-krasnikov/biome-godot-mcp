"""TDD tests for P2 batch-1: describe_node tool."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestDescribeNode:
    async def test_sends_describe_node_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "type: Node3D"})
        m.register(bridge)
        await m.describe_node(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "describe_node"

    async def test_forwards_path(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "type: Node3D"})
        m.register(bridge)
        await m.describe_node(path="/root/Enemy")
        args = bridge.send.call_args[0][1]
        assert args["path"] == "/root/Enemy"

    async def test_returns_description(self):
        data = "type: Node3D\nscript: res://enemy.gd\ngroups: enemies\nchildren: 2"
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": data})
        m.register(bridge)
        result = await m.describe_node(path="/root/Enemy")
        assert result == data

    async def test_returns_empty_data(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        result = await m.describe_node(path="/root/Enemy")
        assert result == ""

"""TDD tests for P2 batch-1: move_node_transform and get_spatial_context tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestMoveNodeTransform:
    async def test_sends_move_node_transform_cmd(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "position: (1, 2, 3)"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy", position="1,2,3")
        assert bridge.send.call_args[0][0] == "move_node_transform"

    async def test_forwards_path(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy", position="1,2,3")
        args = bridge.send.call_args[0][1]
        assert args["path"] == "/root/Enemy"

    async def test_forwards_position(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy", position="1,2,3")
        args = bridge.send.call_args[0][1]
        assert args["position"] == "1,2,3"

    async def test_forwards_rotation(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy", rotation="0,45,0")
        args = bridge.send.call_args[0][1]
        assert args["rotation"] == "0,45,0"

    async def test_forwards_scale(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy", scale="2,2,2")
        args = bridge.send.call_args[0][1]
        assert args["scale"] == "2,2,2"

    async def test_defaults_empty_strings(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.move_node_transform(path="/root/Enemy")
        args = bridge.send.call_args[0][1]
        assert args["position"] == ""
        assert args["rotation"] == ""
        assert args["scale"] == ""

    async def test_returns_data(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "position: (1, 2, 3)"})
        m.register(bridge)
        result = await m.move_node_transform(path="/root/Enemy", position="1,2,3")
        assert result == "position: (1, 2, 3)"


class TestGetSpatialContext:
    async def test_sends_get_spatial_context_cmd(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "global_pos: (0, 0, 0)"})
        m.register(bridge)
        await m.get_spatial_context(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "get_spatial_context"

    async def test_forwards_path(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.get_spatial_context(path="/root/Enemy")
        args = bridge.send.call_args[0][1]
        assert args["path"] == "/root/Enemy"

    async def test_forwards_radius(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.get_spatial_context(path="/root/Enemy", radius=25.0)
        args = bridge.send.call_args[0][1]
        assert args["radius"] == 25.0

    async def test_default_radius(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.get_spatial_context(path="/root/Enemy")
        args = bridge.send.call_args[0][1]
        assert args["radius"] == 10.0

    async def test_returns_data(self):
        from godot_mcp.tools import transform as m
        bridge = _make_bridge({"ok": True, "data": "global_pos: (1, 0, 2)\nnearby: []"})
        m.register(bridge)
        result = await m.get_spatial_context(path="/root/Enemy")
        assert "global_pos" in result

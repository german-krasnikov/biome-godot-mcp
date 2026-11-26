"""TDD tests for P2 batch-1: inspect tool (batch node property inspection)."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestInspect:
    async def test_sends_inspect_cmd(self):
        from godot_mcp.tools import inspect_tool as m
        bridge = _make_bridge({"ok": True, "data": "=== /root/A ===\nname: A"})
        m.register(bridge)
        await m.inspect(paths="/root/A")
        assert bridge.send.call_args[0][0] == "inspect"

    async def test_forwards_paths(self):
        from godot_mcp.tools import inspect_tool as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.inspect(paths="/root/A,/root/B")
        args = bridge.send.call_args[0][1]
        assert args["paths"] == "/root/A,/root/B"

    async def test_returns_data(self):
        data = "=== /root/A ===\nname: A\n=== /root/B ===\nname: B"
        from godot_mcp.tools import inspect_tool as m
        bridge = _make_bridge({"ok": True, "data": data})
        m.register(bridge)
        result = await m.inspect(paths="/root/A,/root/B")
        assert result == data

    async def test_single_path(self):
        from godot_mcp.tools import inspect_tool as m
        bridge = _make_bridge({"ok": True, "data": "=== /root/Enemy ===\ntype: CharacterBody3D"})
        m.register(bridge)
        result = await m.inspect(paths="/root/Enemy")
        assert "/root/Enemy" in result

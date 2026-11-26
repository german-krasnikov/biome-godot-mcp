"""TDD tests for describe_class tool (ClassDB reflection)."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestDescribeClass:
    async def test_sends_describe_class_cmd(self):
        from godot_mcp.tools import reflection as m
        bridge = _make_bridge({"ok": True, "data": "properties:\n  position: Vector2"})
        m.register(bridge)
        await m.describe_class(class_name="Node2D")
        assert bridge.send.call_args[0][0] == "describe_class"

    async def test_forwards_class_name(self):
        from godot_mcp.tools import reflection as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.describe_class(class_name="Node2D")
        assert bridge.send.call_args[0][1]["class_name"] == "Node2D"

    async def test_returns_properties(self):
        from godot_mcp.tools import reflection as m
        data = "properties:\n  position: Vector2\nmethods:\n  get_position() -> Vector2"
        bridge = _make_bridge({"ok": True, "data": data})
        m.register(bridge)
        result = await m.describe_class(class_name="Node2D")
        assert "properties" in result

    async def test_returns_methods(self):
        from godot_mcp.tools import reflection as m
        data = "properties:\n  position: Vector2\nmethods:\n  get_position() -> Vector2"
        bridge = _make_bridge({"ok": True, "data": data})
        m.register(bridge)
        result = await m.describe_class(class_name="Node2D")
        assert "methods" in result

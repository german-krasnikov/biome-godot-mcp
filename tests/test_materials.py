"""TDD tests for P2.2 Material tools — Python layer.

All tests use a mock bridge (no live Godot).
"""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# =============================================================================
# get_material
# =============================================================================

class TestGetMaterial:
    async def test_sends_get_material_cmd(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": "albedo_color: (1, 0, 0, 1)"})
        m.register(bridge)
        await m.get_material(path="res://mat.tres")
        assert bridge.send.call_args[0][0] == "get_material"

    async def test_forwards_path(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_material(path="res://mat.tres")
        assert bridge.send.call_args[0][1]["path"] == "res://mat.tres"

    async def test_returns_data(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": "albedo_color: (1, 0, 0, 1)"})
        m.register(bridge)
        result = await m.get_material(path="res://mat.tres")
        assert "albedo_color" in result


# =============================================================================
# set_material_property
# =============================================================================

class TestSetMaterialProperty:
    async def test_sends_set_material_property_cmd(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": "albedo_color = (1, 0, 0, 1)"})
        m.register(bridge)
        await m.set_material_property(path="res://mat.tres", property="albedo_color", value="1,0,0,1")
        assert bridge.send.call_args[0][0] == "set_material_property"

    async def test_forwards_path_property_value(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.set_material_property(path="res://mat.tres", property="albedo_color", value="1,0,0,1")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "res://mat.tres"
        assert a["property"] == "albedo_color"
        assert a["value"] == "1,0,0,1"

    async def test_returns_data(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": "albedo_color = (1, 0, 0, 1)"})
        m.register(bridge)
        result = await m.set_material_property(path="res://mat.tres", property="albedo_color", value="1,0,0,1")
        assert "albedo_color" in result

    async def test_different_property(self):
        from godot_mcp.tools import materials as m
        bridge = _make_bridge({"ok": True, "data": "metallic = 0.8"})
        m.register(bridge)
        await m.set_material_property(path="res://mat.tres", property="metallic", value="0.8")
        a = bridge.send.call_args[0][1]
        assert a["property"] == "metallic"
        assert a["value"] == "0.8"

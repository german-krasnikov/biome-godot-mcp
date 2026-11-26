"""TDD tests for P2.2 Asset tools — Python layer.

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
# list_assets
# =============================================================================

class TestListAssets:
    async def test_sends_list_assets_cmd(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "res://scene.tscn\nres://player.tres"})
        m.register(bridge)
        await m.list_assets(path="res://")
        assert bridge.send.call_args[0][0] == "list_assets"

    async def test_forwards_path(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.list_assets(path="res://scenes/")
        assert bridge.send.call_args[0][1]["path"] == "res://scenes/"

    async def test_uses_default_path(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.list_assets()
        assert bridge.send.call_args[0][1]["path"] == "res://"

    async def test_forwards_filter(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "res://scene.tscn"})
        m.register(bridge)
        await m.list_assets(path="res://", ext=".tscn")
        assert bridge.send.call_args[0][1]["filter"] == ".tscn"

    async def test_returns_data(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "res://scene.tscn\nres://player.tres"})
        m.register(bridge)
        result = await m.list_assets()
        assert "scene.tscn" in result


# =============================================================================
# get_asset_info
# =============================================================================

class TestGetAssetInfo:
    async def test_sends_get_asset_info_cmd(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "type: PackedScene"})
        m.register(bridge)
        await m.get_asset_info(path="res://scene.tscn")
        assert bridge.send.call_args[0][0] == "get_asset_info"

    async def test_forwards_path(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_asset_info(path="res://scene.tscn")
        assert bridge.send.call_args[0][1]["path"] == "res://scene.tscn"

    async def test_returns_data(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "type: PackedScene\nsize: 1024"})
        m.register(bridge)
        result = await m.get_asset_info(path="res://scene.tscn")
        assert "PackedScene" in result


# =============================================================================
# create_resource
# =============================================================================

class TestCreateResource:
    async def test_sends_create_resource_cmd(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "created: res://mat.tres"})
        m.register(bridge)
        await m.create_resource(resource_type="Resource", path="res://mat.tres")
        assert bridge.send.call_args[0][0] == "create_resource"

    async def test_forwards_type_and_path(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.create_resource(resource_type="Resource", path="res://mat.tres")
        a = bridge.send.call_args[0][1]
        assert a["type"] == "Resource"
        assert a["path"] == "res://mat.tres"

    async def test_forwards_properties(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.create_resource(resource_type="Resource", path="res://r.tres", properties={"speed": "10"})
        a = bridge.send.call_args[0][1]
        assert a["properties"] == {"speed": "10"}

    async def test_returns_data(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "created: res://mat.tres"})
        m.register(bridge)
        result = await m.create_resource(resource_type="Resource", path="res://mat.tres")
        assert "created" in result


# =============================================================================
# import_asset
# =============================================================================

class TestImportAsset:
    async def test_sends_import_asset_cmd(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "imported"})
        m.register(bridge)
        await m.import_asset(path="res://texture.png")
        assert bridge.send.call_args[0][0] == "import_asset"

    async def test_forwards_path(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.import_asset(path="res://texture.png")
        assert bridge.send.call_args[0][1]["path"] == "res://texture.png"

    async def test_returns_data(self):
        from godot_mcp.tools import assets as m
        bridge = _make_bridge({"ok": True, "data": "scan complete"})
        m.register(bridge)
        result = await m.import_asset(path="res://texture.png")
        assert "scan" in result

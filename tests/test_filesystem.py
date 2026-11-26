"""TDD tests for read_file, list_dir, search_files tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestReadFile:
    async def test_sends_read_file_cmd(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "[gd_resource]"})
        m.register(bridge)
        await m.read_file(path="res://data.tres")
        assert bridge.send.call_args[0][0] == "read_file"

    async def test_forwards_path(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "[gd_resource]"})
        m.register(bridge)
        await m.read_file(path="res://data.tres")
        assert bridge.send.call_args[0][1]["path"] == "res://data.tres"

    async def test_returns_file_contents(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "[gd_resource]\ntype = \"Resource\""})
        m.register(bridge)
        result = await m.read_file(path="res://data.tres")
        assert "gd_resource" in result


class TestListDir:
    async def test_sends_list_dir_cmd(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "[dir] scenes\n[file] main.tscn"})
        m.register(bridge)
        await m.list_dir(path="res://")
        assert bridge.send.call_args[0][0] == "list_dir"

    async def test_forwards_path(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.list_dir(path="res://scenes")
        assert bridge.send.call_args[0][1]["path"] == "res://scenes"

    async def test_returns_listing(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "[dir] scenes\n[file] main.tscn"})
        m.register(bridge)
        result = await m.list_dir(path="res://")
        assert "main.tscn" in result


class TestSearchFiles:
    async def test_sends_search_files_cmd(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "res://scripts/enemy.gd"})
        m.register(bridge)
        await m.search_files(pattern="*.gd")
        assert bridge.send.call_args[0][0] == "search_files"

    async def test_forwards_pattern(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.search_files(pattern="*.tscn")
        assert bridge.send.call_args[0][1]["pattern"] == "*.tscn"

    async def test_default_search_path_is_res(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.search_files(pattern="*.gd")
        assert bridge.send.call_args[0][1].get("path", "res://") == "res://"

    async def test_forwards_custom_path(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.search_files(pattern="*.gd", path="res://scripts")
        assert bridge.send.call_args[0][1]["path"] == "res://scripts"

    async def test_returns_matched_files(self):
        from godot_mcp.tools import filesystem as m
        bridge = _make_bridge({"ok": True, "data": "res://scripts/enemy.gd\nres://scripts/player.gd"})
        m.register(bridge)
        result = await m.search_files(pattern="*.gd")
        assert "enemy.gd" in result

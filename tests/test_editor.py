"""TDD tests for P2.6 editor tools — get_editor_mode and get_project_path."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestGetEditorMode:
    async def test_sends_get_editor_mode_cmd(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "gui"})
        m.register(bridge)
        await m.get_editor_mode()
        assert bridge.send.call_args[0][0] == "get_editor_mode"

    async def test_returns_gui(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "gui"})
        m.register(bridge)
        result = await m.get_editor_mode()
        assert result == "gui"

    async def test_returns_headless(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "headless"})
        m.register(bridge)
        result = await m.get_editor_mode()
        assert result == "headless"


class TestUndoLast:
    async def test_sends_undo_last_cmd(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "undone"})
        m.register(bridge)
        await m.undo_last()
        assert bridge.send.call_args[0][0] == "undo_last"

    async def test_returns_data(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "undone"})
        m.register(bridge)
        result = await m.undo_last()
        assert result == "undone"


class TestGetProjectPath:
    async def test_sends_get_project_path_cmd(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "/home/user/MyProject"})
        m.register(bridge)
        await m.get_project_path()
        assert bridge.send.call_args[0][0] == "get_project_path"

    async def test_returns_path(self):
        from godot_mcp.tools import editor as m
        bridge = _make_bridge({"ok": True, "data": "/home/user/MyProject"})
        m.register(bridge)
        result = await m.get_project_path()
        assert result == "/home/user/MyProject"

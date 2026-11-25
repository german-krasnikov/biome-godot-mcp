"""TDD tests for P2.5 compile tools — Python layer. No live Godot."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# =============================================================================
# get_script_errors
# =============================================================================

class TestGetScriptErrors:
    async def test_sends_get_script_errors_cmd(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "no errors"})
        m.register(bridge)
        await m.get_script_errors()
        assert bridge.send.call_args[0][0] == "get_script_errors"

    async def test_no_path_omits_path_key(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "no errors"})
        m.register(bridge)
        await m.get_script_errors()
        a = bridge.send.call_args[0][1]
        assert a.get("path", "") == ""

    async def test_forwards_path_when_given(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "no errors"})
        m.register(bridge)
        await m.get_script_errors(path="res://player.gd")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "res://player.gd"

    async def test_returns_data(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "error: res://bad.gd: parse error"})
        m.register(bridge)
        result = await m.get_script_errors()
        assert "error" in result


# =============================================================================
# is_compiling
# =============================================================================

class TestIsCompiling:
    async def test_sends_is_compiling_cmd(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "false"})
        m.register(bridge)
        await m.is_compiling()
        assert bridge.send.call_args[0][0] == "is_compiling"

    async def test_returns_data(self):
        from godot_mcp.tools import compile as m
        bridge = _make_bridge({"ok": True, "data": "false"})
        m.register(bridge)
        result = await m.is_compiling()
        assert result == "false"

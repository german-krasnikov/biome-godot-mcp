"""TDD tests for P2 batch-2 runtime/performance/build tools.

Covers: get_remote_tree, screenshot_game, get_performance_monitors,
        build_csharp, console_clear, set_active.
"""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _bridge(response=None):
    b = MagicMock()
    b.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return b


# ── get_remote_tree ───────────────────────────────────────────────────────────

class TestGetRemoteTree:
    async def test_sends_get_remote_tree_cmd(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "tree"})
        m.register(b)
        await m.get_remote_tree()
        assert b.send.call_args[0][0] == "get_remote_tree"

    async def test_default_depth_is_3(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "tree"})
        m.register(b)
        await m.get_remote_tree()
        assert b.send.call_args[0][1]["depth"] == 3

    async def test_custom_depth_forwarded(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "tree"})
        m.register(b)
        await m.get_remote_tree(depth=5)
        assert b.send.call_args[0][1]["depth"] == 5

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "(remote)\n/root [Node]"})
        m.register(b)
        result = await m.get_remote_tree()
        assert "remote" in result


# ── screenshot_game ───────────────────────────────────────────────────────────

class TestScreenshotGame:
    async def test_sends_screenshot_game_cmd(self):
        from godot_mcp.tools import screenshot as m
        b = _bridge({"ok": True, "data": "base64data"})
        m.register(b)
        await m.screenshot_game()
        assert b.send.call_args[0][0] == "screenshot_game"

    async def test_returns_data(self):
        from godot_mcp.tools import screenshot as m
        b = _bridge({"ok": True, "data": "abc123=="})
        m.register(b)
        result = await m.screenshot_game()
        assert result == "abc123=="

    async def test_no_args_sent(self):
        from godot_mcp.tools import screenshot as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.screenshot_game()
        assert b.send.call_args[0][1] == {}


# ── get_performance_monitors ──────────────────────────────────────────────────

class TestGetPerformanceMonitors:
    async def test_sends_get_performance_monitors_cmd(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "fps: 60"})
        m.register(b)
        await m.get_performance_monitors()
        assert b.send.call_args[0][0] == "get_performance_monitors"

    async def test_default_monitors_empty_string(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "fps: 60"})
        m.register(b)
        await m.get_performance_monitors()
        assert b.send.call_args[0][1]["monitors"] == ""

    async def test_custom_monitors_forwarded(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "fps: 60"})
        m.register(b)
        await m.get_performance_monitors(monitors="fps,draw_calls")
        assert b.send.call_args[0][1]["monitors"] == "fps,draw_calls"

    async def test_returns_data(self):
        from godot_mcp.tools import editor as m
        b = _bridge({"ok": True, "data": "fps: 60\ndraw_calls: 42"})
        m.register(b)
        result = await m.get_performance_monitors()
        assert "fps" in result


# ── build_csharp ──────────────────────────────────────────────────────────────

class TestBuildCsharp:
    async def test_calls_dotnet_with_project_path(self):
        from godot_mcp.tools import compile as m
        b = _bridge({"ok": True, "data": "/my/project"})
        m.register(b)
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="Build succeeded.", stderr="")
            result = await m.build_csharp(project_path="/my/project")
        mock_run.assert_called_once()
        assert mock_run.call_args[0][0][0] == "dotnet"
        assert "ok" in result

    async def test_fetches_project_path_from_bridge_when_empty(self):
        from godot_mcp.tools import compile as m
        b = _bridge({"ok": True, "data": "/auto/path"})
        m.register(b)
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="ok", stderr="")
            await m.build_csharp()
        b.send.assert_called_once_with("get_project_path", {})
        assert mock_run.call_args[0][0][2] == "/auto/path"

    async def test_returns_err_when_no_project_path(self):
        from godot_mcp.tools import compile as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        result = await m.build_csharp()
        assert result.startswith("err:")

    async def test_returns_err_on_build_failure(self):
        from godot_mcp.tools import compile as m
        b = _bridge({"ok": True, "data": "/p"})
        m.register(b)
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="Build FAILED.")
            result = await m.build_csharp(project_path="/p")
        assert result.startswith("err:")

    async def test_returns_err_when_dotnet_missing(self):
        from godot_mcp.tools import compile as m
        b = _bridge({"ok": True, "data": "/p"})
        m.register(b)
        with patch("subprocess.run", side_effect=FileNotFoundError):
            result = await m.build_csharp(project_path="/p")
        assert "dotnet not found" in result


# ── console_clear ─────────────────────────────────────────────────────────────

class TestConsoleClear:
    async def test_sends_console_clear_cmd(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": "cleared"})
        m.register(b)
        await m.console_clear()
        assert b.send.call_args[0][0] == "console_clear"

    async def test_no_args_sent(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": "cleared"})
        m.register(b)
        await m.console_clear()
        assert b.send.call_args[0][1] == {}

    async def test_returns_data(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": "cleared"})
        m.register(b)
        result = await m.console_clear()
        assert result == "cleared"


# ── set_active ────────────────────────────────────────────────────────────────

class TestSetActive:
    async def test_sends_set_active_cmd(self):
        from godot_mcp.tools import objects as m
        b = _bridge({"ok": True, "data": "active=True: /root/Node"})
        m.register(b)
        await m.set_active("/root/Node", True)
        assert b.send.call_args[0][0] == "set_active"

    async def test_forwards_path(self):
        from godot_mcp.tools import objects as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.set_active("/root/Enemy", False)
        assert b.send.call_args[0][1]["path"] == "/root/Enemy"

    async def test_forwards_active_true(self):
        from godot_mcp.tools import objects as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.set_active("/root/Node", True)
        assert b.send.call_args[0][1]["active"] is True

    async def test_forwards_active_false(self):
        from godot_mcp.tools import objects as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.set_active("/root/Node", False)
        assert b.send.call_args[0][1]["active"] is False

    async def test_returns_data(self):
        from godot_mcp.tools import objects as m
        b = _bridge({"ok": True, "data": "active=False: /root/Node"})
        m.register(b)
        result = await m.set_active("/root/Node", False)
        assert "active=False" in result


# ── DSL registration ──────────────────────────────────────────────────────────

class TestDslRegistration:
    """Verify all 6 new tools exist in the generated catalog."""

    def test_new_tools_in_catalog(self):
        import importlib.util
        path = (
            Path(__file__).parent.parent
            / "server" / "src" / "godot_mcp" / "tools" / "_generated_catalog.py"
        )
        spec = importlib.util.spec_from_file_location("_cat", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        new_tools = {
            "get_remote_tree", "screenshot_game", "get_performance_monitors",
            "build_csharp", "console_clear", "set_active",
        }
        for name in new_tools:
            assert name in mod.TOOL_CATALOG, f"{name} missing from TOOL_CATALOG"

    def test_build_csharp_has_no_forward(self):
        """build_csharp is pure Python — must not appear in C# router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        assert '"build_csharp"' not in text

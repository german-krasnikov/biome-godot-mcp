"""TDD tests for P2.3 Playtest DSL — Python layer.

All tests use a mock bridge (no live Godot).
"""
import sys
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# =============================================================================
# run_playtest — command routing
# =============================================================================

class TestRunPlaytestRouting:
    async def test_sends_run_playtest_cmd(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=1 failed=0"})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /Player|visible")
        assert bridge.send.call_args[0][0] == "run_playtest"

    async def test_forwards_script_text(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        script = "ASSERT /Player|visible"
        await m.run_playtest(script=script)
        assert bridge.send.call_args[0][1]["script"] == script

    async def test_returns_data_string(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=2 failed=0"})
        m.register(bridge)
        result = await m.run_playtest(script="ASSERT /Player|visible")
        assert "PASS" in result

    async def test_forwards_timeout(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /Player|visible", timeout=60)
        assert bridge.send.call_args[0][1]["timeout"] == 60

    async def test_forwards_abort_on_fail(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /Player|visible", abort_on_fail=False)
        assert bridge.send.call_args[0][1]["abort_on_fail"] is False

    async def test_reads_script_from_path(self, tmp_path):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=1 failed=0"})
        m.register(bridge)
        script_file = tmp_path / "test.playtest"
        script_file.write_text("ASSERT /Player|visible", encoding="utf-8")
        await m.run_playtest(path=str(script_file))
        assert bridge.send.call_args[0][1]["script"] == "ASSERT /Player|visible"

    async def test_no_script_no_path_returns_error(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        result = await m.run_playtest()
        assert "error" in result.lower()
        bridge.send.assert_not_called()

    async def test_default_timeout_is_30(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="LOG hello")
        assert bridge.send.call_args[0][1]["timeout"] == 30

    async def test_default_abort_on_fail_is_true(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="LOG hello")
        assert bridge.send.call_args[0][1]["abort_on_fail"] is True

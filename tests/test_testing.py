"""TDD tests for P2.4 GUT Testing integration — Python layer.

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
# run_tests
# =============================================================================

class TestRunTests:
    async def test_sends_run_tests_cmd(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "abc12345"})
        m.register(bridge)
        await m.run_tests()
        assert bridge.send.call_args[0][0] == "run_tests"

    async def test_returns_run_id(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "abc12345"})
        m.register(bridge)
        result = await m.run_tests()
        assert result == "abc12345"

    async def test_forwards_filter(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "run1"})
        m.register(bridge)
        await m.run_tests(name_filter="test_player")
        assert bridge.send.call_args[0][1]["filter"] == "test_player"

    async def test_forwards_path(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "run1"})
        m.register(bridge)
        await m.run_tests(path="res://tests/unit/")
        assert bridge.send.call_args[0][1]["path"] == "res://tests/unit/"

    async def test_no_filter_omits_key(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "run1"})
        m.register(bridge)
        await m.run_tests()
        assert "filter" not in bridge.send.call_args[0][1]

    async def test_no_path_omits_key(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "run1"})
        m.register(bridge)
        await m.run_tests()
        assert "path" not in bridge.send.call_args[0][1]


# =============================================================================
# get_test_run
# =============================================================================

class TestGetTestRun:
    async def test_sends_get_test_run_cmd(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "passed=3 failed=0"})
        m.register(bridge)
        await m.get_test_run(run_id="abc12345")
        assert bridge.send.call_args[0][0] == "get_test_run"

    async def test_forwards_run_id(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "passed=3 failed=0"})
        m.register(bridge)
        await m.get_test_run(run_id="abc12345")
        assert bridge.send.call_args[0][1]["run_id"] == "abc12345"

    async def test_returns_data(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "passed=3 failed=0"})
        m.register(bridge)
        result = await m.get_test_run(run_id="abc12345")
        assert "passed=3" in result


# =============================================================================
# run_tests_wait
# =============================================================================

class TestRunTestsWait:
    async def test_sends_run_tests_wait_cmd(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "passed=5 failed=0"})
        m.register(bridge)
        await m.run_tests_wait()
        assert bridge.send.call_args[0][0] == "run_tests_wait"

    async def test_returns_results(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": "passed=5 failed=0"})
        m.register(bridge)
        result = await m.run_tests_wait()
        assert "passed=5" in result

    async def test_forwards_filter(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_tests_wait(name_filter="test_enemy")
        assert bridge.send.call_args[0][1]["filter"] == "test_enemy"

    async def test_forwards_path(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_tests_wait(path="res://tests/")
        assert bridge.send.call_args[0][1]["path"] == "res://tests/"

    async def test_forwards_timeout(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_tests_wait(timeout=60)
        assert bridge.send.call_args[0][1]["timeout"] == 60

    async def test_default_timeout_is_120(self):
        from godot_mcp.tools import testing as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_tests_wait()
        assert bridge.send.call_args[0][1]["timeout"] == 120

"""Deeper playtest DSL tests — edge cases and error handling."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


@pytest.mark.asyncio
class TestPlaytestEdgeCases:
    async def test_empty_script(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=0 failed=0"})
        m.register(bridge)
        result = await m.run_playtest(script="")
        assert isinstance(result, str)

    async def test_multiline_script(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=2 failed=0"})
        m.register(bridge)
        script = "ASSERT /Player|visible\nASSERT /Enemy|Health|value == 100"
        await m.run_playtest(script=script)
        assert bridge.send.call_args[0][1]["script"] == script

    async def test_script_with_special_chars(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        script = 'ASSERT /Node|prop == "hello world"'
        await m.run_playtest(script=script)
        assert bridge.send.call_args[0][1]["script"] == script

    async def test_timeout_zero(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="LOG test", timeout=0)
        assert bridge.send.call_args[0][1]["timeout"] == 0

    async def test_large_timeout(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="LOG test", timeout=600)
        assert bridge.send.call_args[0][1]["timeout"] == 600


@pytest.mark.asyncio
class TestPlaytestFailures:
    async def test_failed_assertion_returned(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "FAIL passed=0 failed=1 | /Player|visible expected True got False"})
        m.register(bridge)
        result = await m.run_playtest(script="ASSERT /Player|visible")
        assert "FAIL" in result

    async def test_bridge_error_propagates(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": False, "err": "timeout"})
        m.register(bridge)
        result = await m.run_playtest(script="ASSERT /Player|visible")
        assert isinstance(result, str)

    async def test_nonexistent_path_raises_or_returns_error(self, tmp_path):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge()
        m.register(bridge)
        try:
            result = await m.run_playtest(path=str(tmp_path / "nonexistent.playtest"))
            assert "error" in result.lower() or "not found" in result.lower() or not result
        except (FileNotFoundError, OSError):
            pass  # also acceptable


@pytest.mark.asyncio
class TestPlaytestScriptParsing:
    async def test_assert_step_format(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=1 failed=0"})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /Root/Player|Health|value == 100")
        sent_script = bridge.send.call_args[0][1]["script"]
        assert "ASSERT" in sent_script
        assert "/Root/Player" in sent_script

    async def test_log_step_format(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="LOG hello world")
        assert bridge.send.call_args[0][1]["script"] == "LOG hello world"

    async def test_wait_step_format(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="WAIT 1.0")
        assert bridge.send.call_args[0][1]["script"] == "WAIT 1.0"

    async def test_multiple_steps(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS passed=3 failed=0"})
        m.register(bridge)
        script = "ASSERT /A|v\nWAIT 0.5\nASSERT /B|v"
        await m.run_playtest(script=script)
        lines = bridge.send.call_args[0][1]["script"].split("\n")
        assert len(lines) == 3

    async def test_abort_on_fail_true(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /A|v", abort_on_fail=True)
        assert bridge.send.call_args[0][1]["abort_on_fail"] is True

    async def test_abort_on_fail_false(self):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.run_playtest(script="ASSERT /A|v", abort_on_fail=False)
        assert bridge.send.call_args[0][1]["abort_on_fail"] is False


@pytest.mark.asyncio
class TestPlaytestFileReading:
    async def test_reads_utf8_file(self, tmp_path):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": "PASS"})
        m.register(bridge)
        f = tmp_path / "test.playtest"
        f.write_text("ASSERT /Узел|видимость", encoding="utf-8")
        await m.run_playtest(path=str(f))
        assert "Узел" in bridge.send.call_args[0][1]["script"]

    async def test_reads_file_content(self, tmp_path):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        f = tmp_path / "test.playtest"
        f.write_text("ASSERT /A|v\n", encoding="utf-8")
        await m.run_playtest(path=str(f))
        script = bridge.send.call_args[0][1]["script"]
        assert "ASSERT /A|v" in script

    async def test_script_takes_priority_over_path(self, tmp_path):
        from godot_mcp.tools import playtest as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        f = tmp_path / "test.playtest"
        f.write_text("FROM FILE", encoding="utf-8")
        await m.run_playtest(script="FROM ARG", path=str(f))
        assert bridge.send.call_args[0][1]["script"] == "FROM ARG"

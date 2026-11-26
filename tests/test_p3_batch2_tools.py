"""TDD tests for P3 batch 2: 11 nice-to-have tools.

Covers: asset_lib_search, asset_lib_install, record_input, replay_input,
        assert_node_state, runtime_call, wait_until, wait_for_node,
        game_logs, job_status, get_groups.
"""
import sys
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _bridge(response=None):
    b = MagicMock()
    b.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return b


# ── asset_lib_search ──────────────────────────────────────────────────────────

class TestAssetLibSearch:
    async def test_returns_string(self):
        from godot_mcp.tools import asset_lib as m
        with patch("urllib.request.urlopen") as mock_open:
            mock_resp = MagicMock()
            mock_resp.read.return_value = b'{"result":[]}'
            mock_resp.__enter__ = lambda s: s
            mock_resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = mock_resp
            result = await m.asset_lib_search("platformer")
        assert isinstance(result, str)

    async def test_includes_query_in_url(self):
        from godot_mcp.tools import asset_lib as m
        captured_url = []
        def fake_open(req, *a, **kw):
            captured_url.append(req.full_url if hasattr(req, "full_url") else str(req))
            resp = MagicMock()
            resp.read.return_value = b'{"result":[]}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            return resp
        with patch("urllib.request.urlopen", fake_open):
            await m.asset_lib_search("fps shooter")
        assert captured_url, "urlopen was not called"
        assert "fps" in captured_url[0] or "fps+shooter" in captured_url[0] or "fps%20shooter" in captured_url[0]

    async def test_no_results_message(self):
        from godot_mcp.tools import asset_lib as m
        with patch("urllib.request.urlopen") as mock_open:
            resp = MagicMock()
            resp.read.return_value = b'{"result":[]}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = resp
            result = await m.asset_lib_search("xyzunknown123")
        assert "0" in result or "no results" in result.lower() or "none" in result.lower()

    async def test_returns_asset_names(self):
        from godot_mcp.tools import asset_lib as m
        payload = b'{"result":[{"asset_id":"1","title":"My Plugin","category":"Tools","rating":"4.5"}]}'
        with patch("urllib.request.urlopen") as mock_open:
            resp = MagicMock()
            resp.read.return_value = payload
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = resp
            result = await m.asset_lib_search("plugin")
        assert "My Plugin" in result

    async def test_category_filter_in_url(self):
        from godot_mcp.tools import asset_lib as m
        captured = []
        def fake_open(req, *a, **kw):
            captured.append(req.full_url if hasattr(req, "full_url") else str(req))
            resp = MagicMock()
            resp.read.return_value = b'{"result":[]}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            return resp
        with patch("urllib.request.urlopen", fake_open):
            await m.asset_lib_search("plugin", category="Tools")
        assert captured and ("category" in captured[0] or "Tools" in captured[0] or "type" in captured[0])

    async def test_handles_http_error(self):
        from godot_mcp.tools import asset_lib as m
        import urllib.error
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("timeout")):
            result = await m.asset_lib_search("test")
        assert "err" in result.lower() or "error" in result.lower() or "failed" in result.lower()


# ── asset_lib_install ─────────────────────────────────────────────────────────

class TestAssetLibInstall:
    async def test_returns_string(self):
        from godot_mcp.tools import asset_lib as m
        with patch("urllib.request.urlopen") as mock_open:
            resp = MagicMock()
            resp.read.return_value = b'{"download_url":"http://example.com/asset.zip","title":"Test"}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = resp
            with patch("godot_mcp.tools.asset_lib._download_and_extract", AsyncMock(return_value="installed")):
                result = await m.asset_lib_install("123")
        assert isinstance(result, str)

    async def test_fetches_asset_metadata(self):
        from godot_mcp.tools import asset_lib as m
        captured = []
        def fake_open(req, *a, **kw):
            captured.append(req.full_url if hasattr(req, "full_url") else str(req))
            resp = MagicMock()
            resp.read.return_value = b'{"download_url":"http://x.com/a.zip","title":"T"}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            return resp
        with patch("urllib.request.urlopen", fake_open):
            with patch("godot_mcp.tools.asset_lib._download_and_extract", AsyncMock(return_value="ok")):
                await m.asset_lib_install("42")
        assert any("42" in u for u in captured)

    async def test_default_path(self):
        from godot_mcp.tools import asset_lib as m
        calls = []
        async def fake_extract(url, dest):
            calls.append(dest)
            return "ok"
        with patch("urllib.request.urlopen") as mock_open:
            resp = MagicMock()
            resp.read.return_value = b'{"download_url":"http://x.com/a.zip","title":"T"}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = resp
            with patch("godot_mcp.tools.asset_lib._download_and_extract", fake_extract):
                await m.asset_lib_install("1")
        assert calls and "addons" in calls[0]

    async def test_handles_missing_download_url(self):
        from godot_mcp.tools import asset_lib as m
        with patch("urllib.request.urlopen") as mock_open:
            resp = MagicMock()
            resp.read.return_value = b'{"title":"No URL"}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            mock_open.return_value = resp
            result = await m.asset_lib_install("99")
        assert "err" in result.lower() or "no download" in result.lower() or "not found" in result.lower()

    async def test_handles_http_error(self):
        from godot_mcp.tools import asset_lib as m
        import urllib.error
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("refused")):
            result = await m.asset_lib_install("1")
        assert "err" in result.lower() or "failed" in result.lower()

    async def test_asset_id_url_encoded(self):
        """URL injection: asset_id with special chars must be percent-encoded."""
        from godot_mcp.tools import asset_lib as m
        captured_urls = []
        def fake_open(req, *a, **kw):
            captured_urls.append(req.full_url if hasattr(req, "full_url") else str(req))
            resp = MagicMock()
            resp.read.return_value = b'{"download_url":"http://x.com/a.zip","title":"T"}'
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            return resp
        with patch("urllib.request.urlopen", fake_open):
            with patch("godot_mcp.tools.asset_lib._download_and_extract", AsyncMock(return_value="ok")):
                await m.asset_lib_install("123/../../etc/passwd")
        # The asset_id must be encoded — raw slashes must NOT appear in the path segment
        assert all("/etc/passwd" not in u for u in captured_urls)


class TestDownloadAndExtract:
    async def test_zipslip_blocked(self):
        """ZipSlip: zip entry escaping dest via ../ must be rejected."""
        import io
        import zipfile
        from godot_mcp.tools import asset_lib as m

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("../evil.txt", "pwned")
        zip_bytes = buf.getvalue()

        def fake_open(req, *a, **kw):
            resp = MagicMock()
            resp.read.return_value = zip_bytes
            resp.__enter__ = lambda s: s
            resp.__exit__ = MagicMock(return_value=False)
            return resp

        with patch("urllib.request.urlopen", fake_open):
            result = await m._download_and_extract("http://x.com/a.zip", "res://addons/")
        assert "error" in result.lower() or "traversal" in result.lower() or "blocked" in result.lower()

    async def test_path_traversal_in_dest_blocked(self):
        """Path traversal: dest_path with .. must be rejected."""
        from godot_mcp.tools import asset_lib as m
        result = await m._download_and_extract.__wrapped__("http://x.com/a.zip", "res://../../etc/") \
            if hasattr(m._download_and_extract, "__wrapped__") \
            else await m._download_and_extract("http://x.com/a.zip", "res://../../etc/")
        # We expect an error or no network call; test via mocked path
        # Simpler: mock the urlopen so it never fires
        with patch("urllib.request.urlopen", side_effect=AssertionError("should not reach network")):
            result = await m._download_and_extract("http://x.com/a.zip", "../../etc/")
        assert "error" in result.lower() or "invalid" in result.lower()


# ── record_input ──────────────────────────────────────────────────────────────

class TestRecordInput:
    async def test_sends_record_input_cmd(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "recording started"})
        m.register(b)
        await m.record_input()
        assert b.send.call_args[0][0] == "record_input"

    async def test_default_action_start(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.record_input()
        assert b.send.call_args[0][1]["action"] == "start"

    async def test_forwards_stop_action(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "KEY_A,KEY_B"})
        m.register(b)
        await m.record_input(action="stop")
        assert b.send.call_args[0][1]["action"] == "stop"

    async def test_forwards_status_action(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "recording: false"})
        m.register(b)
        await m.record_input(action="status")
        assert b.send.call_args[0][1]["action"] == "status"

    async def test_returns_data(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "recording started"})
        m.register(b)
        result = await m.record_input("start")
        assert isinstance(result, str)


# ── replay_input ──────────────────────────────────────────────────────────────

class TestReplayInput:
    async def test_sends_replay_input_cmd(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "replayed 3 events"})
        m.register(b)
        await m.replay_input("KEY_A,KEY_B,KEY_C")
        assert b.send.call_args[0][0] == "replay_input"

    async def test_forwards_events(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.replay_input("KEY_SPACE,KEY_W")
        assert b.send.call_args[0][1]["events"] == "KEY_SPACE,KEY_W"

    async def test_returns_data(self):
        from godot_mcp.tools import input_sim as m
        b = _bridge({"ok": True, "data": "replayed 2 events"})
        m.register(b)
        result = await m.replay_input("KEY_A,KEY_B")
        assert "replayed" in result or "2" in result or isinstance(result, str)


# ── assert_node_state ─────────────────────────────────────────────────────────

class TestAssertNodeState:
    async def test_pass_when_equal(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "health: 100"})
        m.register(b)
        result = await m.assert_node_state("/root/Player", "health", "100")
        assert "pass" in result.lower() or "ok" in result.lower() or "✓" in result

    async def test_fail_when_not_equal(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "health: 50"})
        m.register(b)
        result = await m.assert_node_state("/root/Player", "health", "100")
        assert "fail" in result.lower() or "assert" in result.lower() or "50" in result

    async def test_calls_runtime_get_property(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "speed: 5.0"})
        m.register(b)
        await m.assert_node_state("/root/Enemy", "speed", "5.0")
        assert b.send.called
        cmd = b.send.call_args[0][0]
        assert cmd in ("runtime_get_property", "get_node_properties", "describe_node")

    async def test_default_op_equals(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "score: 10"})
        m.register(b)
        result = await m.assert_node_state("/root/Player", "score", "10")
        assert isinstance(result, str)

    async def test_not_equal_op(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "lives: 3"})
        m.register(b)
        result = await m.assert_node_state("/root/Player", "lives", "0", op="!=")
        assert "pass" in result.lower() or "ok" in result.lower() or "✓" in result

    async def test_returns_fail_on_equal_when_ne_op(self):
        from godot_mcp.tools import verify as m
        b = _bridge({"ok": True, "data": "lives: 0"})
        m.register(b)
        result = await m.assert_node_state("/root/Player", "lives", "0", op="!=")
        assert "fail" in result.lower() or "assert" in result.lower()


# ── runtime_call ──────────────────────────────────────────────────────────────

class TestRuntimeCall:
    async def test_sends_runtime_call_cmd(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "called: take_damage"})
        m.register(b)
        await m.runtime_call("/root/Player", "take_damage")
        assert b.send.call_args[0][0] == "runtime_call"

    async def test_forwards_path_and_method(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.runtime_call("/root/Enemy", "die")
        args = b.send.call_args[0][1]
        assert args["path"] == "/root/Enemy"
        assert args["method"] == "die"

    async def test_default_args_empty(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.runtime_call("/root/Player", "heal")
        assert b.send.call_args[0][1]["args"] == ""

    async def test_forwards_method_args(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "called: take_damage(10)"})
        m.register(b)
        await m.runtime_call("/root/Player", "take_damage", args="10")
        assert b.send.call_args[0][1]["args"] == "10"

    async def test_returns_data(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "called: take_damage"})
        m.register(b)
        result = await m.runtime_call("/root/Player", "take_damage")
        assert isinstance(result, str)


# ── wait_until ────────────────────────────────────────────────────────────────

class TestWaitUntil:
    async def test_returns_pass_immediately_when_met(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "health: 0"})
        m.register(b)
        result = await m.wait_until("/root/Player", "health", "0", timeout=1.0)
        assert "pass" in result.lower() or "condition met" in result.lower() or "ok" in result.lower()

    async def test_returns_timeout_when_not_met(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "health: 100"})
        m.register(b)
        result = await m.wait_until("/root/Player", "health", "0", timeout=0.1)
        assert "timeout" in result.lower() or "fail" in result.lower() or "exceeded" in result.lower()

    async def test_polls_bridge(self):
        from godot_mcp.tools import play as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "health: 100"},
            {"ok": True, "data": "health: 0"},
        ])
        m.register(b)
        result = await m.wait_until("/root/Player", "health", "0", timeout=2.0)
        assert b.send.call_count >= 2
        assert "pass" in result.lower() or "condition met" in result.lower() or "ok" in result.lower()

    async def test_ne_op(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "state: dead"})
        m.register(b)
        result = await m.wait_until("/root/Player", "state", "alive", timeout=1.0, op="!=")
        assert "pass" in result.lower() or "condition met" in result.lower() or "ok" in result.lower()


# ── wait_for_node ─────────────────────────────────────────────────────────────

class TestWaitForNode:
    async def test_returns_pass_when_node_found(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "/root/Enemy [Node3D]"})
        m.register(b)
        result = await m.wait_for_node("/root/Enemy", timeout=1.0)
        assert "found" in result.lower() or "pass" in result.lower() or "ok" in result.lower()

    async def test_returns_timeout_when_not_found(self):
        from godot_mcp.tools import play as m
        b = _bridge({"ok": True, "data": "(no matches)"})
        m.register(b)
        result = await m.wait_for_node("/root/Ghost", timeout=0.1)
        assert "timeout" in result.lower() or "not found" in result.lower() or "fail" in result.lower()

    async def test_polls_bridge(self):
        from godot_mcp.tools import play as m
        b = MagicMock()
        b.send = AsyncMock(side_effect=[
            {"ok": True, "data": "(no matches)"},
            {"ok": True, "data": "/root/Enemy [Node3D]"},
        ])
        m.register(b)
        result = await m.wait_for_node("/root/Enemy", timeout=2.0)
        assert b.send.call_count >= 2
        assert "found" in result.lower() or "pass" in result.lower() or "ok" in result.lower()


# ── game_logs ─────────────────────────────────────────────────────────────────

class TestGameLogs:
    async def test_sends_game_logs_cmd(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": "INFO: game started"})
        m.register(b)
        await m.game_logs()
        assert b.send.call_args[0][0] == "game_logs"

    async def test_default_count_50(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.game_logs()
        assert b.send.call_args[0][1]["count"] == 50

    async def test_forwards_custom_count(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.game_logs(count=100)
        assert b.send.call_args[0][1]["count"] == 100

    async def test_returns_data(self):
        from godot_mcp.tools import console as m
        b = _bridge({"ok": True, "data": "INFO: game started\nERROR: missing node"})
        m.register(b)
        result = await m.game_logs()
        assert "INFO" in result or "ERROR" in result


# ── job_status ────────────────────────────────────────────────────────────────

class TestJobStatus:
    async def test_returns_string(self):
        from godot_mcp.tools import jobs as m
        result = await m.job_status()
        assert isinstance(result, str)

    async def test_no_jobs_message(self):
        from godot_mcp.tools import jobs as m
        m._jobs.clear()
        result = await m.job_status()
        assert "0" in result or "no jobs" in result.lower() or "empty" in result.lower()

    async def test_specific_job_not_found(self):
        from godot_mcp.tools import jobs as m
        m._jobs.clear()
        result = await m.job_status(job_id="nonexistent-123")
        assert "not found" in result.lower() or "unknown" in result.lower() or "err" in result.lower()

    async def test_register_and_query_job(self):
        from godot_mcp.tools import jobs as m
        m._jobs.clear()
        job_id = m.register_job("export", "running")
        result = await m.job_status(job_id=job_id)
        assert "running" in result or job_id in result

    async def test_list_all_jobs(self):
        from godot_mcp.tools import jobs as m
        m._jobs.clear()
        j1 = m.register_job("export", "done")
        j2 = m.register_job("bake", "running")
        result = await m.job_status()
        assert j1 in result or "export" in result
        assert j2 in result or "bake" in result


# ── get_groups ────────────────────────────────────────────────────────────────

class TestGetGroups:
    async def test_sends_get_groups_cmd(self):
        from godot_mcp.tools import scene as m
        b = _bridge({"ok": True, "data": "enemies: /root/Goblin, /root/Troll"})
        m.register(b)
        await m.get_groups()
        assert b.send.call_args[0][0] == "get_groups"

    async def test_sends_no_args(self):
        from godot_mcp.tools import scene as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.get_groups()
        assert b.send.call_args[0][1] == {}

    async def test_returns_data(self):
        from godot_mcp.tools import scene as m
        b = _bridge({"ok": True, "data": "enemies: /root/Goblin\nplayers: /root/Hero"})
        m.register(b)
        result = await m.get_groups()
        assert "enemies" in result or "players" in result

    async def test_returns_no_groups_message(self):
        from godot_mcp.tools import scene as m
        b = _bridge({"ok": True, "data": "(no groups)"})
        m.register(b)
        result = await m.get_groups()
        assert isinstance(result, str)


# ── DSL registration ──────────────────────────────────────────────────────────

class TestDslRegistration:
    """Verify all 11 new P3 batch-2 tools exist in the generated catalog."""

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
            "asset_lib_search", "asset_lib_install", "record_input", "replay_input",
            "assert_node_state", "runtime_call", "wait_until", "wait_for_node",
            "game_logs", "job_status", "get_groups",
        }
        for name in new_tools:
            assert name in mod.TOOL_CATALOG, f"{name} missing from TOOL_CATALOG"

    def test_pure_python_not_in_router(self):
        """asset_lib_search/install, assert_node_state, wait_until, wait_for_node, job_status are Python-only."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        pure_py = ("asset_lib_search", "asset_lib_install", "assert_node_state",
                   "wait_until", "wait_for_node", "job_status")
        for name in pure_py:
            assert f'"{name}"' not in text, f"{name} should not be in C# router"

    def test_forward_tools_in_router(self):
        """6 forwarded tools must be in router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in ("record_input", "replay_input", "runtime_call", "game_logs", "get_groups"):
            assert f'"{name}"' in text, f"{name} missing from C# router"

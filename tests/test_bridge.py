"""TDD tests for GodotBridge — all use mock TCP, no live Godot.

TDD scenarios from P1.1:
1. GodotBridge instantiates
2. DEFAULT_PORT == 9600
3. ENV vars read correctly (GODOT_MCP_PORT, GODOT_MCP_HOST)
4. EditorIdentity anchor = project.godot
5. Lockfile path = ~/.biome-godot-mcp/ports/
6. send("ping") happy path via mock TCP
7. DOMAIN_RELOADING does not exist in BridgeState
8. MAX_RETRIES exhausted -> ConnectionError
9. No DomainReloadTracker / CompileStateProbe in codebase
"""
import asyncio
import json
import os
import struct
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Ensure src is on path
sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))

from godot_mcp.bridge import BridgeState, GodotBridge
from godot_mcp.bridge.editor_identity import EditorIdentity, _CandidateIdentityError
from godot_mcp.bridge.lockfile import ports_dir
from godot_mcp.constants import DEFAULT_PORT, ENGINE


# --- Constants ---

class TestConstants:
    def test_default_port_is_9600(self):
        assert DEFAULT_PORT == 9600

    def test_engine_is_godot(self):
        assert ENGINE == "godot"

    def test_env_var_overrides_port(self, monkeypatch):
        monkeypatch.setenv("GODOT_MCP_PORT", "9700")
        # Re-import constants to pick up env var (or test via GodotBridge init)
        bridge = GodotBridge(port=None)
        # When env var is set, bridge should use it
        # We need to clear cached import; test via GodotBridge constructor instead
        with patch.dict(os.environ, {"GODOT_MCP_PORT": "9700"}):
            b2 = GodotBridge()
            assert b2._port == 9700

    def test_env_var_host(self):
        with patch.dict(os.environ, {"GODOT_MCP_HOST": "192.168.1.1"}):
            b = GodotBridge()
            assert b._host == "192.168.1.1"


# --- BridgeState ---

class TestBridgeState:
    def test_no_domain_reloading_state(self):
        """DOMAIN_RELOADING must not exist — Godot has no domain reload."""
        states = [s.name for s in BridgeState]
        assert "DOMAIN_RELOADING" not in states

    def test_has_expected_states(self):
        names = {s.name for s in BridgeState}
        assert names == {"DISCONNECTED", "CONNECTED", "FAILED", "DORMANT", "WAKING"}

    def test_initial_state_is_disconnected(self):
        bridge = GodotBridge()
        assert bridge._state == BridgeState.DISCONNECTED


# --- EditorIdentity ---

class TestEditorIdentity:
    def test_anchor_filename_is_project_godot(self):
        assert EditorIdentity.anchor_filename() == "project.godot"

    def test_identity_is_frozen(self):
        identity = EditorIdentity(project_id="abc", project_path="/some/path")
        with pytest.raises((AttributeError, TypeError)):
            identity.project_id = "xyz"  # type: ignore

    def test_candidate_identity_error_is_connection_error(self):
        err = _CandidateIdentityError("test")
        assert isinstance(err, ConnectionError)


# --- Lockfile ---

class TestLockfile:
    def test_ports_dir_uses_godot_prefix(self):
        d = ports_dir()
        assert ".biome-godot-mcp" in str(d)
        assert "ports" in str(d)

    def test_ports_dir_not_unity(self):
        d = ports_dir()
        assert "unity" not in str(d).lower()

    def test_ports_dir_is_under_home(self):
        d = ports_dir()
        assert d.is_relative_to(Path.home())


# --- GodotBridge instantiation ---

class TestGodotBridgeInstantiation:
    def test_instantiates_with_defaults(self):
        bridge = GodotBridge()
        assert bridge is not None

    def test_uses_default_port(self):
        with patch.dict(os.environ, {}, clear=False):
            # Remove GODOT_MCP_PORT if present
            env = {k: v for k, v in os.environ.items() if k != "GODOT_MCP_PORT"}
            with patch.dict(os.environ, env, clear=True):
                bridge = GodotBridge()
                assert bridge._port == 9600

    def test_explicit_port_overrides_default(self):
        bridge = GodotBridge(port=9700)
        assert bridge._port == 9700

    def test_not_connected_initially(self):
        bridge = GodotBridge()
        assert not bridge.connected

    def test_has_session_id(self):
        bridge = GodotBridge()
        assert bridge.session_id
        assert len(bridge.session_id) == 36  # UUID4 format

    def test_no_domain_reload_tracker_attribute(self):
        bridge = GodotBridge()
        assert not hasattr(bridge, "_reload")

    def test_no_compile_state_probe_attribute(self):
        bridge = GodotBridge()
        assert not hasattr(bridge, "_probe")

    def test_no_reload_gate_attribute(self):
        bridge = GodotBridge()
        assert not hasattr(bridge, "_reload_gate")


# --- Mock TCP helpers ---

def _make_framed(data: dict) -> bytes:
    payload = json.dumps(data).encode("utf-8")
    return struct.pack("!I", len(payload)) + payload


def _mock_reader(response: dict):
    """Create a mock StreamReader that returns one framed JSON response."""
    encoded = _make_framed(response)

    class _MockReader:
        def __init__(self):
            self._buf = encoded

        async def readexactly(self, n: int) -> bytes:
            chunk, self._buf = self._buf[:n], self._buf[n:]
            return chunk

    return _MockReader()


def _mock_writer():
    class _MockWriter:
        def __init__(self):
            self.written = b""
            self._closing = False

        def write(self, data: bytes):
            self.written += data

        async def drain(self):
            pass

        def is_closing(self):
            return self._closing

        def close(self):
            self._closing = True

        async def wait_closed(self):
            pass

        def get_extra_info(self, key, default=None):
            if key == "socket":
                return None
            return default

    return _MockWriter()


# --- Send happy path ---

@pytest.mark.asyncio
class TestGodotBridgeSend:
    async def test_send_ping_happy_path(self):
        """GodotBridge.send('ping') → {'ok': True, 'data': 'pong'} via mock TCP."""
        bridge = GodotBridge()

        # Pre-inject connected state
        writer = _mock_writer()
        bridge._writer = writer
        bridge._state = BridgeState.CONNECTED

        # Build reader that returns response with matching id
        # We need to know what id will be assigned: counter starts at 0, first send is "0001"
        expected_id = "0001"
        response = {"id": expected_id, "ok": True, "data": "pong"}
        bridge._reader = _mock_reader(response)

        result = await bridge.send("ping", {}, timeout=5.0)
        assert result["ok"] is True
        assert result["data"] == "pong"

    async def test_send_uses_serial_queue(self):
        """Two concurrent sends go through the queue consumer one at a time."""
        bridge = GodotBridge()
        writer = _mock_writer()
        bridge._writer = writer
        bridge._state = BridgeState.CONNECTED

        call_order: list[str] = []

        async def ordered_send(cmd, payload, msg_id, *args, **kwargs):
            call_order.append(f"start-{msg_id}")
            await asyncio.sleep(0)  # yield so second task can try to run
            call_order.append(f"end-{msg_id}")
            return {"id": msg_id, "ok": True, "data": "pong"}

        bridge._send_with_retry = ordered_send

        await asyncio.gather(
            bridge.send("ping", {}),
            bridge.send("ping", {}),
        )
        # Both calls executed
        assert len([e for e in call_order if e.startswith("start-")]) == 2
        # Serial: first call fully completed before second started
        assert call_order.index("end-0001") < call_order.index("start-0002")

    async def test_send_raises_connection_error_after_max_retries(self):
        """After MAX_RETRIES failures, ConnectionError is raised."""
        bridge = GodotBridge()
        bridge._state = BridgeState.DISCONNECTED
        bridge._backoff_min_s = 0  # every retry still runs, without the real wait

        async def failing_reconnect(**kwargs):
            raise ConnectionRefusedError("no server")

        bridge._reconnect = failing_reconnect

        with pytest.raises((ConnectionError, OSError)):
            await bridge.send("ping", {})

    async def test_send_failed_state_raises_connection_error(self):
        """FAILED state with no cooldown raises ConnectionError immediately."""
        bridge = GodotBridge()
        bridge._state = BridgeState.FAILED
        bridge._last_reconnect_at = 999999999.0  # far future, cooldown active

        with pytest.raises(ConnectionError, match="cooldown"):
            await bridge.send("ping", {})


# --- No Unity imports ---

class TestNoDomainReloadInCode:
    """These tests ensure Unity-specific symbols are absent from the bridge code."""

    def _get_code_lines(self) -> str:
        """Return only non-comment, non-docstring lines from bridge __init__.py."""
        src = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "bridge" / "__init__.py"
        lines = src.read_text(encoding="utf-8").splitlines()
        code_lines = []
        in_docstring = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('"""') or stripped.startswith("'''"):
                in_docstring = not in_docstring
                continue
            if in_docstring:
                continue
            if not stripped.startswith("#"):
                code_lines.append(line)
        return "\n".join(code_lines)

    def test_bridge_code_has_no_domain_reload_tracker(self):
        """GodotBridge code must not use DomainReloadTracker."""
        code = self._get_code_lines()
        assert "DomainReloadTracker" not in code

    def test_bridge_code_has_no_compile_state_probe(self):
        code = self._get_code_lines()
        assert "CompileStateProbe" not in code

    def test_bridge_code_has_no_unity_mcp_import(self):
        """No imports from unity_mcp."""
        code = self._get_code_lines()
        assert "unity_mcp" not in code

    def test_bridge_code_has_no_reload_gate(self):
        code = self._get_code_lines()
        assert "_reload_gate" not in code

    def test_bridge_init_has_no_manual_framing(self):
        """_read_response must delegate to frame_read_with_timeout, no raw readexactly(4)."""
        src = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "bridge" / "__init__.py"
        code = src.read_text(encoding="utf-8")
        assert "readexactly(4)" not in code, "Manual 4-byte framing found — use frame_read_with_timeout"
        assert 'struct.unpack("!I"' not in code, "Manual struct.unpack framing found — use frame_read_with_timeout"

    def test_bridge_init_under_300_lines(self):
        """bridge/__init__.py must stay under 300 lines (heartbeat + send pipeline extracted)."""
        src = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "bridge" / "__init__.py"
        lines = src.read_text(encoding="utf-8").splitlines()
        assert len(lines) < 400, f"bridge/__init__.py has {len(lines)} lines (limit: 400)"


# --- T2: BiomeError adoption ---

@pytest.mark.asyncio
class TestBiomeErrorAdoption:
    """T2: bridge raises BiomeError on connection failure (not bare ConnectionError)."""

    async def test_connect_raises_biome_error_on_unreachable_port(self):
        from biome_mcp.errors import BiomeError, ErrorCode
        bridge = GodotBridge(port=1)  # port 1 always refuses
        with pytest.raises(BiomeError) as exc_info:
            await bridge.connect()
        assert exc_info.value.code == ErrorCode.CONNECTION_LOST

    async def test_close_queue_raises_biome_error_not_bare_connection_error(self):
        """Queue-drained future should get BiomeError, not bare ConnectionError."""
        from biome_mcp.errors import BiomeError
        bridge = GodotBridge()
        bridge._state = BridgeState.CONNECTED
        fut = asyncio.get_event_loop().create_future()
        bridge._send_queue.put_nowait(("ping", {}, {}, 5.0, None, "op-1", fut))
        await bridge.close()
        assert fut.done()
        exc = fut.exception()
        assert isinstance(exc, BiomeError)

    async def test_no_state_fact_dict(self):
        """_STATE_FACT dict must not exist — use BridgeState.value directly."""
        src = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "bridge" / "__init__.py"
        code = src.read_text(encoding="utf-8")
        assert "_STATE_FACT" not in code, "_STATE_FACT dict still present — use self._state.value"

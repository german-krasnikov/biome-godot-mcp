"""Bridge resilience tests — reconnection, errors, edge cases."""
from __future__ import annotations

import asyncio
import json
import struct
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))

from godot_mcp.bridge import BridgeState, GodotBridge


def _make_framed(data: dict) -> bytes:
    payload = json.dumps(data).encode("utf-8")
    return struct.pack("!I", len(payload)) + payload


def _mock_reader(response: dict):
    encoded = _make_framed(response)

    class _R:
        def __init__(self):
            self._buf = encoded

        async def readexactly(self, n: int) -> bytes:
            chunk, self._buf = self._buf[:n], self._buf[n:]
            return chunk

    return _R()


def _mock_writer():
    class _W:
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
            return None if key == "socket" else default

    return _W()


# ── State transitions ────────────────────────────────────────────────────────


class TestBridgeStateTransitions:
    def test_initial_state_disconnected(self):
        b = GodotBridge()
        assert b._state == BridgeState.DISCONNECTED

    def test_connected_state_after_inject(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()
        assert b._state == BridgeState.CONNECTED

    def test_failed_state_set(self):
        b = GodotBridge()
        b._state = BridgeState.FAILED
        assert b._state == BridgeState.FAILED

    def test_dormant_state_set(self):
        b = GodotBridge()
        b._state = BridgeState.DORMANT
        assert b._state == BridgeState.DORMANT

    def test_waking_state_set(self):
        b = GodotBridge()
        b._state = BridgeState.WAKING
        assert b._state == BridgeState.WAKING

    def test_all_states_have_string_values(self):
        for s in BridgeState:
            assert isinstance(s.value, str)

    def test_states_are_distinct(self):
        values = [s.value for s in BridgeState]
        assert len(values) == len(set(values))

    def test_bridge_state_count_is_5(self):
        assert len(BridgeState) == 5


# ── Connection errors ────────────────────────────────────────────────────────


@pytest.mark.asyncio
class TestConnectionErrors:
    async def test_send_while_disconnected_attempts_reconnect(self):
        b = GodotBridge()
        b._state = BridgeState.DISCONNECTED
        b._backoff_min_s = 0  # every retry still runs, without the real wait
        reconnect_called = False

        async def mock_reconnect(**kwargs):
            nonlocal reconnect_called
            reconnect_called = True
            raise ConnectionRefusedError("no server")

        b._reconnect = mock_reconnect
        with pytest.raises((ConnectionError, OSError)):
            await b.send("ping", {})
        assert reconnect_called

    async def test_send_timeout_propagates(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()

        async def slow_read(n):
            await asyncio.sleep(10)
            return b""

        class SlowReader:
            async def readexactly(self, n):
                await asyncio.sleep(10)
                return b""

        b._reader = SlowReader()
        with pytest.raises((asyncio.TimeoutError, ConnectionError, OSError)):
            await b.send("ping", {}, timeout=0.01)

    async def test_multiple_sends_while_disconnected(self):
        b = GodotBridge()
        b._state = BridgeState.DISCONNECTED
        b._backoff_min_s = 0  # every retry still runs, without the real wait
        call_count = 0

        async def counting_reconnect(**kwargs):
            nonlocal call_count
            call_count += 1
            raise ConnectionRefusedError("no server")

        b._reconnect = counting_reconnect
        for _ in range(3):
            with pytest.raises((ConnectionError, OSError)):
                await b.send("ping", {})
        assert call_count >= 3


# ── Frame encoding ───────────────────────────────────────────────────────────


class TestFrameEncoding:
    def test_empty_payload_frames(self):
        data = {}
        framed = _make_framed(data)
        payload = json.dumps(data).encode()
        assert len(framed) == 4 + len(payload)
        length = struct.unpack("!I", framed[:4])[0]
        assert length == len(payload)

    def test_unicode_payload(self):
        data = {"msg": "Привет мир 🎮"}
        framed = _make_framed(data)
        payload = json.dumps(data).encode()
        length = struct.unpack("!I", framed[:4])[0]
        assert length == len(payload)

    def test_large_payload(self):
        data = {"data": "x" * 100000}
        framed = _make_framed(data)
        length = struct.unpack("!I", framed[:4])[0]
        assert length > 100000

    def test_nested_json_payload(self):
        data = {"nested": {"a": [1, 2, 3], "b": {"c": True}}}
        framed = _make_framed(data)
        payload = json.dumps(data).encode()
        assert framed[4:] == payload

    def test_frame_header_is_big_endian(self):
        data = {"k": "v"}
        payload = json.dumps(data).encode()
        framed = _make_framed(data)
        expected = struct.pack(">I", len(payload))
        assert framed[:4] == expected


# ── Bridge properties ────────────────────────────────────────────────────────


class TestBridgeProperties:
    def test_connected_false_when_no_writer(self):
        b = GodotBridge()
        assert not b.connected

    def test_connected_false_when_writer_closing(self):
        b = GodotBridge()
        w = _mock_writer()
        w.close()
        b._writer = w
        b._state = BridgeState.CONNECTED
        assert not b.connected

    def test_session_id_is_uuid(self):
        b = GodotBridge()
        parts = b.session_id.split("-")
        assert len(parts) == 5

    def test_different_bridges_have_different_sessions(self):
        b1 = GodotBridge()
        b2 = GodotBridge()
        assert b1.session_id != b2.session_id

    def test_port_attribute(self):
        b = GodotBridge(port=9700)
        assert b._port == 9700

    def test_host_default(self):
        b = GodotBridge()
        assert b._host == "127.0.0.1"


# ── Close behavior ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
class TestBridgeClose:
    async def test_close_clears_writer(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()
        b._reader = _mock_reader({"id": "1", "ok": True})
        await b.close()
        assert b._writer is None
        assert b._reader is None

    async def test_close_when_already_disconnected(self):
        b = GodotBridge()
        b._state = BridgeState.DISCONNECTED
        await b.close()
        assert b._writer is None

    async def test_double_close(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()
        await b.close()
        await b.close()
        assert b._writer is None


# ── Send happy path variations ───────────────────────────────────────────────


@pytest.mark.asyncio
class TestSendVariations:
    async def test_send_with_empty_args(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()
        b._reader = _mock_reader({"id": "0001", "ok": True, "data": "pong"})
        result = await b.send("ping", {}, timeout=5.0)
        assert result["ok"] is True

    async def test_send_with_complex_args(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        w = _mock_writer()
        b._writer = w
        response = {"id": "0001", "ok": True, "data": "done"}
        b._reader = _mock_reader(response)
        result = await b.send("set_property", {"path": "/root/Node", "prop": "visible", "value": "true"}, timeout=5.0)
        assert result["ok"] is True

    async def test_send_error_response(self):
        b = GodotBridge()
        b._state = BridgeState.CONNECTED
        b._writer = _mock_writer()
        b._reader = _mock_reader({"id": "0001", "ok": False, "err": "not found"})
        result = await b.send("get_node", {"path": "/missing"}, timeout=5.0)
        assert result["ok"] is False
        assert "not found" in result.get("err", "")


# ── Backoff ──────────────────────────────────────────────────────────────────


class TestBackoff:
    def test_backoff_imports_available(self):
        from godot_mcp.bridge import BridgeState
        assert BridgeState is not None

    def test_bridge_has_backoff_attributes(self):
        b = GodotBridge()
        assert hasattr(b, "_backoff_min_s") or hasattr(b, "_max_retries")

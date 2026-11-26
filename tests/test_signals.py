"""TDD tests for P2.1 Signals tools — Python layer.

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
# list_signals
# =============================================================================

class TestListSignals:
    async def test_sends_list_signals_cmd(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "pressed()\ntoggled(bool)"})
        m.register(bridge)
        await m.list_signals(path="/root/Button")
        assert bridge.send.call_args[0][0] == "list_signals"

    async def test_forwards_path(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.list_signals(path="/root/Button")
        assert bridge.send.call_args[0][1]["path"] == "/root/Button"

    async def test_returns_data(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "pressed()\ntoggled(bool)"})
        m.register(bridge)
        result = await m.list_signals(path="/root/Button")
        assert "pressed" in result


# =============================================================================
# wire_signal
# =============================================================================

class TestWireSignal:
    async def test_sends_wire_signal_cmd(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "connected"})
        m.register(bridge)
        await m.wire_signal(
            path="/root/Button",
            signal="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        assert bridge.send.call_args[0][0] == "wire_signal"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "connected"})
        m.register(bridge)
        await m.wire_signal(
            path="/root/Button",
            signal="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Button"
        assert a["signal"] == "pressed"
        assert a["target_path"] == "/root/GameManager"
        assert a["target_method"] == "on_button_pressed"

    async def test_returns_data(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "connected: pressed → on_button_pressed"})
        m.register(bridge)
        result = await m.wire_signal(
            path="/root/Button",
            signal="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        assert "connected" in result


# =============================================================================
# get_signal_connections
# =============================================================================

class TestDisconnectSignal:
    async def test_sends_disconnect_signal_cmd(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "disconnected"})
        m.register(bridge)
        await m.disconnect_signal(
            path="/root/Button",
            signal_name="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        assert bridge.send.call_args[0][0] == "disconnect_signal"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "disconnected"})
        m.register(bridge)
        await m.disconnect_signal(
            path="/root/Button",
            signal_name="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Button"
        assert a["signal_name"] == "pressed"
        assert a["target_path"] == "/root/GameManager"
        assert a["target_method"] == "on_button_pressed"

    async def test_returns_data(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "disconnected: pressed → on_button_pressed"})
        m.register(bridge)
        result = await m.disconnect_signal(
            path="/root/Button",
            signal_name="pressed",
            target_path="/root/GameManager",
            target_method="on_button_pressed",
        )
        assert "disconnected" in result


class TestGetSignalConnections:
    async def test_sends_get_signal_connections_cmd(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "/root/GameManager::on_button_pressed"})
        m.register(bridge)
        await m.get_signal_connections(path="/root/Button", signal="pressed")
        assert bridge.send.call_args[0][0] == "get_signal_connections"

    async def test_forwards_path_and_signal(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_signal_connections(path="/root/Button", signal="pressed")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Button"
        assert a["signal"] == "pressed"

    async def test_returns_data(self):
        from godot_mcp.tools import signals as m
        bridge = _make_bridge({"ok": True, "data": "/root/GameManager::on_button_pressed"})
        m.register(bridge)
        result = await m.get_signal_connections(path="/root/Button", signal="pressed")
        assert "GameManager" in result

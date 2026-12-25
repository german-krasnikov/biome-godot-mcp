"""TDD tests for P1.3 Godot MCP tools — Python layer.

All tests use a mock bridge (no live Godot).
Arranged by tool module: scene, objects, console, screenshot, batch.
"""
import sys
import time
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))

# --- Mock bridge factory ---

def _make_bridge(response=None):
    """Bridge mock whose send() returns `response` or {'ok': True, 'data': ''}."""
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# =============================================================================
# scene.py
# =============================================================================

class TestGetSceneTree:
    async def test_sends_get_scene_tree_cmd(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": "root:Node3D"})
        m.register(bridge)
        await m.get_scene_tree()
        bridge.send.assert_called_once()
        call_args = bridge.send.call_args
        assert call_args[0][0] == "get_scene_tree"

    async def test_default_depth_is_3(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": "tree"})
        m.register(bridge)
        await m.get_scene_tree()
        args_sent = bridge.send.call_args[0][1]
        assert args_sent.get("depth") == 3

    async def test_custom_depth_forwarded(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": "tree"})
        m.register(bridge)
        await m.get_scene_tree(depth=5)
        args_sent = bridge.send.call_args[0][1]
        assert args_sent.get("depth") == 5

    async def test_returns_data_string(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": "root:Node3D\n  child:Node2D"})
        m.register(bridge)
        result = await m.get_scene_tree()
        assert "root:Node3D" in result


class TestFindNodes:
    async def test_sends_find_nodes_cmd(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": "/root/Enemy"})
        m.register(bridge)
        await m.find_nodes(pattern="Enemy*")
        bridge.send.assert_called_once()
        assert bridge.send.call_args[0][0] == "find_nodes"

    async def test_forwards_pattern(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.find_nodes(pattern="Enemy*")
        args_sent = bridge.send.call_args[0][1]
        assert args_sent.get("pattern") == "Enemy*"

    async def test_forwards_type_filter(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.find_nodes(pattern="*", type_filter="Node3D")
        args_sent = bridge.send.call_args[0][1]
        assert args_sent.get("type_filter") == "Node3D"

    async def test_type_filter_optional(self):
        from godot_mcp.tools import scene as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.find_nodes(pattern="*")
        args_sent = bridge.send.call_args[0][1]
        # type_filter absent or empty is fine
        assert "pattern" in args_sent


# =============================================================================
# objects.py
# =============================================================================

class TestGetNodeProperties:
    async def test_sends_get_node_properties_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "position: 0,0,0"})
        m.register(bridge)
        await m.get_node_properties(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "get_node_properties"

    async def test_forwards_path(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_node_properties(path="/root/Enemy")
        assert bridge.send.call_args[0][1]["path"] == "/root/Enemy"


class TestSetProperty:
    async def test_sends_set_property_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.set_property(path="/root/Enemy", prop="position", value="1,2,3")
        assert bridge.send.call_args[0][0] == "set_property"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "ok"})
        m.register(bridge)
        await m.set_property(path="/root/Enemy", prop="position", value="1,2,3")
        a = bridge.send.call_args[0][1]
        assert a["path"] == "/root/Enemy"
        assert a["prop"] == "position"
        assert a["value"] == "1,2,3"


class TestCreateNode:
    async def test_sends_create_node_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "/root/NewNode"})
        m.register(bridge)
        await m.create_node(type="Node3D", parent="/root", name="NewNode")
        assert bridge.send.call_args[0][0] == "create_node"

    async def test_forwards_type_parent_name(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "/root/NewNode"})
        m.register(bridge)
        await m.create_node(type="Node3D", parent="/root", name="NewNode")
        a = bridge.send.call_args[0][1]
        assert a["type"] == "Node3D"
        assert a["parent"] == "/root"
        assert a["name"] == "NewNode"


class TestDeleteNode:
    async def test_sends_delete_node_cmd(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "deleted"})
        m.register(bridge)
        await m.delete_node(path="/root/Enemy")
        assert bridge.send.call_args[0][0] == "delete_node"

    async def test_forwards_path(self):
        from godot_mcp.tools import objects as m
        bridge = _make_bridge({"ok": True, "data": "deleted"})
        m.register(bridge)
        await m.delete_node(path="/root/Enemy")
        assert bridge.send.call_args[0][1]["path"] == "/root/Enemy"


# =============================================================================
# console.py
# =============================================================================

class TestGetConsole:
    async def test_sends_get_console_cmd(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge({"ok": True, "data": "log line 1\nlog line 2"})
        m.register(bridge)
        await m.get_console()
        assert bridge.send.call_args[0][0] == "get_console"

    async def test_default_count_50(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_console()
        assert bridge.send.call_args[0][1].get("count") == 50

    async def test_custom_count_forwarded(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        await m.get_console(count=100)
        assert bridge.send.call_args[0][1].get("count") == 100


class TestConsoleMark:
    async def test_returns_mark_id_string(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge()
        m.register(bridge)
        mark = await m.console_mark()
        assert isinstance(mark, str)
        assert len(mark) > 0

    async def test_mark_contains_timestamp(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge()
        m.register(bridge)
        before = time.time()
        mark = await m.console_mark()
        after = time.time()
        # mark should encode a timestamp parseable from "mark:<ts>" format
        assert mark.startswith("mark:")
        ts_str = mark.split(":")[1]
        ts = float(ts_str)
        assert before <= ts <= after + 1

    async def test_consecutive_marks_differ(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge()
        m.register(bridge)
        m1 = await m.console_mark()
        m2 = await m.console_mark()
        assert m1 != m2

    async def test_no_tcp_call_for_mark(self):
        """console_mark is pure Python — no bridge.send call."""
        from godot_mcp.tools import console as m
        bridge = _make_bridge()
        m.register(bridge)
        await m.console_mark()
        bridge.send.assert_not_called()


class TestGetConsoleSince:
    async def test_sends_get_console_since_cmd(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge({"ok": True, "data": "new log"})
        m.register(bridge)
        mark = f"mark:{time.time()}:e1"
        await m.get_console_since(mark_id=mark)
        assert bridge.send.call_args[0][0] == "get_console_since"

    async def test_forwards_since_timestamp(self):
        from godot_mcp.tools import console as m
        bridge = _make_bridge({"ok": True, "data": ""})
        m.register(bridge)
        ts = time.time()
        mark = f"mark:{ts}:e1"
        await m.get_console_since(mark_id=mark)
        a = bridge.send.call_args[0][1]
        # Should forward the since timestamp or mark_id
        assert "since" in a or "mark_id" in a


# =============================================================================
# screenshot.py
# =============================================================================

class TestScreenshot:
    async def test_sends_screenshot_cmd(self):
        from godot_mcp.tools import screenshot as m
        bridge = _make_bridge({"ok": True, "data": "iVBORw0KGgo="})
        m.register(bridge)
        await m.screenshot()
        assert bridge.send.call_args[0][0] == "screenshot"

    async def test_returns_data(self):
        from godot_mcp.tools import screenshot as m
        b64 = "iVBORw0KGgo="
        bridge = _make_bridge({"ok": True, "data": b64})
        m.register(bridge)
        result = await m.screenshot()
        assert b64 in result


# =============================================================================
# batch.py
# =============================================================================

class TestBatch:
    async def test_sends_batch_cmd(self):
        from godot_mcp.tools import batch as m
        bridge = _make_bridge({"ok": True, "data": "[1] ok:"})
        m.register(bridge)
        await m.batch(ops=["get_scene_tree", "godot_screenshot"])
        assert bridge.send.call_args[0][0] == "batch"

    async def test_forwards_ops(self):
        from godot_mcp.tools import batch as m
        bridge = _make_bridge({"ok": True, "data": "[1] ok:"})
        m.register(bridge)
        ops = [{"cmd": "get_scene_tree", "args": {"depth": 2}}, "godot_screenshot"]
        await m.batch(ops=ops)
        a = bridge.send.call_args[0][1]
        tree = {"depth": 2, "format": "legacy", "max_nodes": -1, "include_ids": False}
        assert a["ops"] == [{"cmd": "get_scene_tree", "args": tree}, {"cmd": "screenshot"}]

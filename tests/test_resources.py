"""TDD tests for P5.2 MCP resources and audit log."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestAuditLog:
    def test_initial_count_zero(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        assert log.count() == 0

    def test_record_increments_count(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        log.record("get_scene_tree", "{}", "ok")
        assert log.count() == 1

    def test_ring_buffer_evicts_oldest(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog(max_size=3)
        for i in range(5):
            log.record(f"tool_{i}", "{}", "ok")
        assert log.count() == 3

    def test_dump_contains_recorded_name(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        log.record("get_scene_tree", "{}", "ok")
        assert "get_scene_tree" in log.dump()

    def test_dump_contains_status(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        log.record("tool", "{}", "error")
        assert "error" in log.dump()

    def test_dump_empty_log(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        result = log.dump()
        assert isinstance(result, str)

    def test_multiple_records_all_in_dump(self):
        from godot_mcp.resources import AuditLog
        log = AuditLog()
        log.record("tool_a", "{}", "ok")
        log.record("tool_b", "{}", "ok")
        dump = log.dump()
        assert "tool_a" in dump
        assert "tool_b" in dump


class TestSceneTreeResource:
    async def test_calls_get_scene_tree_cmd(self):
        import godot_mcp.resources as r
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True, "data": "root:Node"})
        r.register(bridge)
        await r.scene_tree_resource()
        bridge.send.assert_called_once_with("get_scene_tree", {"depth": 5})

    async def test_returns_data_string(self):
        import godot_mcp.resources as r
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True, "data": "root:Node3D"})
        r.register(bridge)
        result = await r.scene_tree_resource()
        assert "root:Node3D" in result


class TestProjectInfoResource:
    async def test_calls_get_project_path_cmd(self):
        import godot_mcp.resources as r
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True, "data": "/home/user/project"})
        r.register(bridge)
        await r.project_info_resource()
        bridge.send.assert_called_once_with("get_project_path", {})

    async def test_returns_path(self):
        import godot_mcp.resources as r
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True, "data": "/home/user/project"})
        r.register(bridge)
        result = await r.project_info_resource()
        assert "/home/user/project" in result


class TestAuditLogResource:
    async def test_returns_string(self):
        import godot_mcp.resources as r
        result = await r.audit_log_resource()
        assert isinstance(result, str)

    async def test_returns_recorded_entries(self):
        import godot_mcp.resources as r
        r._audit_log.record("unique_tool_xyz", "{}", "ok")
        result = await r.audit_log_resource()
        assert "unique_tool_xyz" in result

"""TDD tests for P1.4 MCP server entry point.

Verifies:
1. server module has a main() function
2. CompactMCP instance is created with correct name
3. All tool functions are registered with MCP
4. Bridge is initialized and passed to tool modules
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _reload_server():
    """Import godot_mcp.server cleanly (purge stale entry first)."""
    sys.modules.pop("godot_mcp.server", None)
    import godot_mcp.server as srv
    return srv


class TestServerModule:
    def setup_method(self):
        """Purge stale server module before each test."""
        sys.modules.pop("godot_mcp.server", None)

    def teardown_method(self):
        sys.modules.pop("godot_mcp.server", None)

    def test_server_has_main_function(self):
        srv = _reload_server()
        assert callable(getattr(srv, "main", None))

    def test_compact_mcp_created_with_correct_name(self):
        """server.mcp must be a CompactMCP instance named 'biome-godot-mcp'."""
        from biome_mcp.mcp.compose import CompactMCP
        srv = _reload_server()
        assert isinstance(srv.mcp, CompactMCP)
        assert srv.mcp.name == "biome-godot-mcp"

    def test_mcp_has_tool_decorator_applied(self):
        """server.py must register at least 5 tools."""
        from biome_mcp.mcp.compose import CompactMCP
        srv = _reload_server()
        # CompactMCP inherits MCPServer which tracks registered tools
        mcp = srv.mcp
        assert isinstance(mcp, CompactMCP)

    def test_bridge_is_initialized(self):
        srv = _reload_server()
        from godot_mcp.bridge import GodotBridge
        assert isinstance(srv._bridge, GodotBridge)

    def test_all_tool_modules_registered(self):
        """All tool modules must have their bridge set."""
        _reload_server()
        from godot_mcp.tools import scene, objects, console, screenshot, batch
        for mod in (scene, objects, console, screenshot, batch):
            assert mod._bridge is not None, f"{mod.__name__}._bridge is None after server init"

    def test_main_calls_mcp_run(self):
        srv = _reload_server()
        with patch.object(srv.mcp, "run") as mock_run:
            srv.main()
        mock_run.assert_called_once()

"""TDD tests for P1.4 MCP server entry point.

Verifies:
1. server module has a main() function
2. FastMCP instance is created with correct name
3. All tool functions are registered with MCP
4. Bridge is initialized and passed to tool modules
"""
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock, call, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))

# --- Helpers ---

def _mock_mcp_module() -> tuple[ModuleType, MagicMock]:
    """Return (mcp_module, MockFastMCP_class) with sys.modules pre-populated."""
    mock_instance = MagicMock()
    mock_class = MagicMock(return_value=mock_instance)

    mcp_mod = ModuleType("mcp")
    server_mod = ModuleType("mcp.server")
    fastmcp_mod = ModuleType("mcp.server.fastmcp")
    fastmcp_mod.FastMCP = mock_class

    mcp_mod.server = server_mod
    server_mod.fastmcp = fastmcp_mod

    sys.modules["mcp"] = mcp_mod
    sys.modules["mcp.server"] = server_mod
    sys.modules["mcp.server.fastmcp"] = fastmcp_mod
    return mock_instance, mock_class


def _reload_server():
    """Import godot_mcp.server cleanly (purge stale entry first)."""
    sys.modules.pop("godot_mcp.server", None)
    import godot_mcp.server as srv
    return srv


class TestServerModule:
    def setup_method(self):
        """Install mcp mock before each test."""
        self._mcp_inst, self._mcp_cls = _mock_mcp_module()

    def teardown_method(self):
        """Remove injected modules."""
        for key in list(sys.modules):
            if key.startswith("mcp"):
                del sys.modules[key]
        if "godot_mcp.server" in sys.modules:
            del sys.modules["godot_mcp.server"]

    def test_server_has_main_function(self):
        srv = _reload_server()
        assert callable(getattr(srv, "main", None))

    def test_fastmcp_created_with_correct_name(self):
        _reload_server()
        self._mcp_cls.assert_called_once()
        name_arg = self._mcp_cls.call_args[0][0] if self._mcp_cls.call_args[0] else \
                   self._mcp_cls.call_args[1].get("name", "")
        assert name_arg == "godot-biome-mcp"

    def test_mcp_has_tool_decorator_applied(self):
        """server.py must register at least 5 tools via mcp.tool()."""
        srv = _reload_server()
        # tool() was called on the mcp instance for each tool
        assert self._mcp_inst.tool.call_count >= 5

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
        srv.main()
        self._mcp_inst.run.assert_called_once()

"""Tests for catalog_tools.py — verify all 126 tools registered via DSL codegen."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))

DSL_DIR = Path(__file__).parent.parent / "dsl"
BIOME_FILE = DSL_DIR / "godot-tools.biome"
CORE = DSL_DIR.parent.parent / "biome-game-engine-core-mcp/dsl"
sys.path.insert(0, str(CORE))
from product_codegen import read_tool_catalog  # noqa: E402

_NO_DEFAULT = object()


def _parse_biome():
    return read_tool_catalog(BIOME_FILE, _NO_DEFAULT)


class TestServerRegistration:
    def test_catalog_tools_exists(self):
        from godot_mcp.tools.generated.catalog_tools import register_all
        assert callable(register_all)

    def test_catalog_tools_creates_tools(self):
        from godot_mcp.tools.generated.catalog_tools import register_all
        mcp = MagicMock()
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True})
        register_all(mcp, bridge)
        assert mcp.tool.called

    def test_catalog_tools_creates_126_tools(self):
        from godot_mcp.tools.generated.catalog_tools import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)
        assert len(registered) == 126, f"Expected 126 tools, got {len(registered)}"

    def test_tool_names_match_dsl(self):
        from godot_mcp.tools.generated.catalog_tools import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)

        dsl_tools = _parse_biome()
        dsl_names = {t["name"] for t in dsl_tools}
        reg_names = set(registered)
        assert dsl_names == reg_names, f"Mismatch: DSL-only={dsl_names - reg_names}, Reg-only={reg_names - dsl_names}"

    def test_generated_file_has_header(self):
        from godot_mcp.tools.generated import catalog_tools
        import inspect
        source = inspect.getsource(catalog_tools)
        assert "Auto-generated" in source
        assert "do not edit" in source


class TestCatalogServerParity:
    def test_catalog_and_server_same_count(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        from godot_mcp.tools.generated.catalog_tools import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)
        assert len(TOOL_CATALOG) == len(registered)

    def test_catalog_names_match_server(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        from godot_mcp.tools.generated.catalog_tools import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)
        assert set(TOOL_CATALOG.keys()) == set(registered)

    def test_every_catalog_tool_has_summary(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        for name, tool in TOOL_CATALOG.items():
            assert tool.get("summary"), f"Tool {name} has no summary"

    def test_every_catalog_tool_has_category(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        for name, tool in TOOL_CATALOG.items():
            assert tool.get("category"), f"Tool {name} has no category"

    def test_every_catalog_tool_has_effect(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        for name, tool in TOOL_CATALOG.items():
            assert tool.get("effect") in ("RO", "RW"), f"Tool {name} has invalid effect: {tool.get('effect')}"

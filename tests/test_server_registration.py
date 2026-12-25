"""Tests for _generated_server.py — verify all 127 tools registered via DSL codegen."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


DSL_DIR = Path(__file__).parent.parent / "dsl"
BIOME_FILE = DSL_DIR / "godot-tools.biome"


def _parse_biome():
    sys.path.insert(0, str(DSL_DIR))
    from biome_parser import parse_biome
    return parse_biome(BIOME_FILE)


class TestServerRegistration:
    def test_register_all_exists(self):
        from godot_mcp.tools._generated_server import register_all
        assert callable(register_all)

    def test_register_all_creates_tools(self):
        from godot_mcp.tools._generated_server import register_all
        mcp = MagicMock()
        bridge = MagicMock()
        bridge.send = AsyncMock(return_value={"ok": True})
        register_all(mcp, bridge)
        assert mcp.tool.called

    def test_register_all_creates_127_tools(self):
        from godot_mcp.tools._generated_server import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)
        assert len(registered) == 127, f"Expected 127 tools, got {len(registered)}"

    @pytest.mark.dsl_compiler
    def test_tool_names_match_dsl(self):
        from godot_mcp.tools._generated_server import register_all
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
        from godot_mcp.tools import _generated_server
        import inspect
        source = inspect.getsource(_generated_server)
        assert "Auto-generated" in source
        assert "do not edit" in source

    def test_bridge_modules_list(self):
        from godot_mcp.tools._generated_server import _BRIDGE_MODULES
        assert isinstance(_BRIDGE_MODULES, list)
        assert len(_BRIDGE_MODULES) > 30

    def test_no_meta_in_bridge_modules(self):
        from godot_mcp.tools._generated_server import _BRIDGE_MODULES
        module_names = [m.__name__.split(".")[-1] for m in _BRIDGE_MODULES]
        assert "meta" not in module_names
        assert "help_tool" not in module_names


class TestCatalogServerParity:
    def test_catalog_and_server_same_count(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        from godot_mcp.tools._generated_server import register_all
        mcp = MagicMock()
        registered = []
        mcp.tool.return_value = lambda f: (registered.append(f.__name__), f)[1]
        bridge = MagicMock()
        bridge.send = AsyncMock()
        register_all(mcp, bridge)
        assert len(TOOL_CATALOG) == len(registered)

    def test_catalog_names_match_server(self):
        from godot_mcp.tools._generated_catalog import TOOL_CATALOG
        from godot_mcp.tools._generated_server import register_all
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


# --- T6: CompactMCP adoption ---

class TestCompactMCPAdoption:
    """T6: server.py must use CompactMCP, not bare FastMCP."""

    def setup_method(self):
        # Purge stale cached server module so server.py re-executes cleanly.
        for key in list(sys.modules):
            if key.startswith("godot_mcp.server"):
                del sys.modules[key]

    def test_mcp_is_compact(self):
        """server.mcp must be a CompactMCP instance."""
        from biome_mcp.mcp.compose import CompactMCP
        from godot_mcp.server import mcp
        assert isinstance(mcp, CompactMCP), (
            f"Expected CompactMCP, got {type(mcp).__name__}"
        )

    @pytest.mark.asyncio
    async def test_native_client_reads_skill_and_receives_plain_text(self):
        from fastmcp import Client
        from fastmcp.skills.client import SkillsClientExtension
        from godot_mcp.server import mcp
        from godot_mcp.skills import BATCH_SKILL

        async with Client(mcp, extensions=[SkillsClientExtension()]) as client:
            tools = await client.list_tools()
            assert len(tools) == 127
            assert all(tool.output_schema is None for tool in tools)
            assert "execute_batch" in (await client.read_resource("biome://catalog"))[0].text
            skill = await client.read_skill(f"skill://{BATCH_SKILL.name}/SKILL.md")
            assert BATCH_SKILL.instructions.strip() in skill.files["SKILL.md"].decode()

    def test_server_name_unchanged(self):
        from godot_mcp.server import mcp
        assert mcp.name == "biome-godot-mcp"

"""TDD tests for P5.3 help tool."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestHelpAll:
    async def test_returns_string(self):
        from godot_mcp.tools.help_tool import help as h
        result = await h()
        assert isinstance(result, str)

    async def test_contains_get_scene_tree(self):
        from godot_mcp.tools.help_tool import help as h
        result = await h()
        assert "get_scene_tree" in result

    async def test_lists_multiple_tools(self):
        from godot_mcp.tools.help_tool import help as h, TOOL_DOCS
        result = await h()
        for name in list(TOOL_DOCS.keys())[:5]:
            assert name in result, f"{name} not in help output"


class TestHelpSpecific:
    async def test_returns_summary_for_known_tool(self):
        from godot_mcp.tools.help_tool import help as h
        result = await h(tool_name="get_scene_tree")
        assert isinstance(result, str)
        assert len(result) > 0

    async def test_contains_tool_name_in_output(self):
        from godot_mcp.tools.help_tool import help as h
        result = await h(tool_name="get_scene_tree")
        assert "get_scene_tree" in result

    async def test_unknown_tool_returns_fallback(self):
        from godot_mcp.tools.help_tool import help as h
        result = await h(tool_name="nonexistent_tool_xyz")
        assert isinstance(result, str)
        assert len(result) > 0

    async def test_contains_example_for_known_tool(self):
        from godot_mcp.tools.help_tool import help as h, TOOL_DOCS
        tool_name = next(
            (k for k, v in TOOL_DOCS.items() if v.get("example")), None
        )
        if tool_name:
            result = await h(tool_name=tool_name)
            assert TOOL_DOCS[tool_name]["example"] in result


class TestToolDocs:
    def test_tool_docs_is_dict(self):
        from godot_mcp.tools.help_tool import TOOL_DOCS
        assert isinstance(TOOL_DOCS, dict)

    def test_tool_docs_has_at_least_10_entries(self):
        from godot_mcp.tools.help_tool import TOOL_DOCS
        assert len(TOOL_DOCS) >= 10

    def test_each_entry_has_summary(self):
        from godot_mcp.tools.help_tool import TOOL_DOCS
        for name, doc in TOOL_DOCS.items():
            assert "summary" in doc, f"{name} missing 'summary'"

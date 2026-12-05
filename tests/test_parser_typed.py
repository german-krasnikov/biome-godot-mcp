"""TDD tests for parse_tools_typed — returns ToolSchema instances."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

DSL_DIR = Path(__file__).parent.parent / "dsl"
BIOME_FILE = DSL_DIR / "godot-tools.biome"

sys.path.insert(0, str(DSL_DIR))
import biome_parser  # noqa: E402

pytestmark = pytest.mark.dsl_compiler

EXPECTED_TOOLS = 126


def test_parse_tools_typed_exists():
    assert hasattr(biome_parser, "parse_tools_typed"), "parse_tools_typed not found in parser"


def test_parse_tools_typed_returns_tool_schema_list():
    from biome_editor import ToolSchema
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    assert isinstance(tools, list)
    assert all(isinstance(t, ToolSchema) for t in tools)


def test_parse_tools_typed_count_matches_dicts():
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    dicts = biome_parser.parse_biome(BIOME_FILE)
    assert len(tools) == len(dicts) == EXPECTED_TOOLS


def test_parse_tools_typed_name_and_category():
    from biome_editor import ToolSchema
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    first = tools[0]
    assert isinstance(first, ToolSchema)
    assert first.name  # non-empty
    assert first.category  # non-empty


def test_parse_tools_typed_effect_is_enum():
    from biome_editor import ToolEffect
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    for t in tools:
        assert isinstance(t.effect, ToolEffect)


def test_parse_tools_typed_args_are_arg_schema():
    from biome_editor import ArgSchema
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    # find a tool with args
    with_args = [t for t in tools if t.args]
    assert with_args, "Expected at least one tool with args"
    for arg in with_args[0].args:
        assert isinstance(arg, ArgSchema)


def test_parse_tools_typed_preserves_level():
    tools = biome_parser.parse_tools_typed(BIOME_FILE)
    # levels are int or "ALWAYS"
    for t in tools:
        assert isinstance(t.level, (int, str, type(None)))


def test_parse_tools_typed_does_not_break_parse_biome():
    """parse_biome still returns list[dict] after the new function is added."""
    dicts = biome_parser.parse_biome(BIOME_FILE)
    assert isinstance(dicts[0], dict)
    assert "name" in dicts[0]


@pytest.mark.parametrize(
    ("declarations", "diagnostic"),
    [
        ('TOOL bad TOOL RO "Bad"\n  TYPO forbidden\nEND', "TOOLS_UNKNOWN_KEYWORD"),
        ('TOOL bad TOOL RO "Bad"', "TOOLS_SYNTAX"),
        ('TOOL bad TOOL RO "Bad"\n  ARG item int "One"\n  ARG item int "Two"\nEND', "TOOLS_DUPLICATE"),
    ],
)
def test_parse_biome_rejects_malformed_tool_declarations(tmp_path, capfd, declarations, diagnostic):
    catalog = tmp_path / "tools.biome"
    catalog.write_text(f"SURFACE tools\n{declarations}\n", encoding="utf-8")
    with pytest.raises(subprocess.CalledProcessError):
        biome_parser.parse_biome(catalog)
    assert diagnostic in capfd.readouterr().err

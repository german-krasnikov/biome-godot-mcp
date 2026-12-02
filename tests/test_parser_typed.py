"""Tests for read_tool_catalog — returns list[dict] with correct shapes."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

DSL_DIR = Path(__file__).parent.parent / "dsl"
BIOME_FILE = DSL_DIR / "godot-tools.biome"
CORE = DSL_DIR.parent.parent / "biome-game-engine-core-mcp/dsl"
sys.path.insert(0, str(CORE))
from product_codegen import read_tool_catalog  # noqa: E402

_NO_DEFAULT = object()
EXPECTED_TOOLS = 126


def test_returns_list_of_dicts():
    tools = read_tool_catalog(BIOME_FILE, _NO_DEFAULT)
    assert isinstance(tools, list)
    assert all(isinstance(t, dict) for t in tools)


def test_count():
    tools = read_tool_catalog(BIOME_FILE, _NO_DEFAULT)
    assert len(tools) == EXPECTED_TOOLS


def test_required_fields():
    tools = read_tool_catalog(BIOME_FILE, _NO_DEFAULT)
    for t in tools:
        for field in ("name", "category", "effect", "summary", "args"):
            assert field in t, f"Tool missing '{field}': {t.get('name')}"


def test_args_shape():
    tools = read_tool_catalog(BIOME_FILE, _NO_DEFAULT)
    for t in tools:
        for a in t["args"]:
            for field in ("name", "type", "required", "description"):
                assert field in a, f"Arg missing '{field}' in {t['name']}"


def test_required_args_have_sentinel():
    tools = read_tool_catalog(BIOME_FILE, _NO_DEFAULT)
    for t in tools:
        for a in t["args"]:
            if a["required"]:
                assert a["default"] is _NO_DEFAULT, (
                    f"{t['name']}.{a['name']}: required arg should have sentinel default"
                )

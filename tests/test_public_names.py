"""Public names must be consistent across catalog, CLI, MCP, and batch modes."""

import sys
from unittest.mock import AsyncMock

import pytest
from biome_editor.public_names import public_vocabulary, validate_public_catalog
from fastmcp import Client
from fastmcp.exceptions import ToolError

import godot_mcp.server  # noqa: F401  # load it before a test replaces GodotBridge: it subclasses the real one
from godot_mcp.tools._generated_catalog import NATIVE_COMMANDS, TOOL_CATALOG


def test_catalog_completely_cuts_over_to_the_core_vocabulary():
    assert len(TOOL_CATALOG) == 127
    validate_public_catalog("godot", TOOL_CATALOG)
    assert NATIVE_COMMANDS["execute_batch"] == "batch"
    assert NATIVE_COMMANDS["set_particle_property"] == "set_vfx"
    assert "particle_system" not in NATIVE_COMMANDS


@pytest.mark.asyncio
@pytest.mark.parametrize("compact", [False, True])
async def test_mcp_catalog_and_calls_reject_retired_names(compact):
    from godot_mcp.server import create_server

    retired = {old for old in public_vocabulary("godot").values() if old}
    bridge = AsyncMock()
    server = create_server(bridge, compact=compact)
    async with Client(server) as client:
        listed = {tool.name for tool in await client.list_tools()}
        assert not retired & listed
        catalog_text = (await client.read_resource("biome://catalog"))[0].text
        public_names = {row.split()[0] for row in catalog_text.splitlines() if row and " [" in row}
        assert public_names == TOOL_CATALOG.keys()
        for name in retired:
            result = await client.call_tool(name, {}, raise_on_error=False)
            assert result.is_error, name
            if compact:
                hidden = await client.call_tool("tool_help", {"tool": name}, raise_on_error=False)
                assert hidden.is_error, name
                denied = await client.call_tool("read_game_tool", {"tool": name}, raise_on_error=False)
                assert denied.is_error, name
    bridge.send.assert_not_awaited()


@pytest.mark.parametrize("retired", ["godot_batch", "batch", "get_console", "particle_system"])
def test_cli_rejects_retired_or_private_names_before_connecting(monkeypatch, capsys, retired):
    from godot_mcp import cli

    monkeypatch.setattr(cli, "_latest_port", lambda: pytest.fail("Must check public name before connecting"))
    with pytest.raises(SystemExit) as exc:
        cli.main(["call", retired, "--args", "{}"])
    assert exc.value.code == 1
    assert f"Unknown public tool: {retired}" in capsys.readouterr().err


def test_cli_calls_canonical_name_with_private_bridge_command(monkeypatch, capsys):
    from godot_mcp import cli

    bridge = AsyncMock()
    bridge.send.return_value = {"ok": True, "data": "(no console entries)"}
    monkeypatch.setattr("godot_mcp.bridge.GodotBridge", lambda port=None: bridge)
    monkeypatch.setattr(sys, "argv", ["gbiome", "call", "get_console_logs", "--args", '{"count":2}', "--port", "9700"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 0
    bridge.send.assert_awaited_once_with("get_console", {"count": 2})
    assert capsys.readouterr().out == "(no console entries)\n"


@pytest.mark.asyncio
async def test_batch_preflight_preserves_continue_and_atomic_semantics():
    from godot_mcp.tools import batch

    bridge = AsyncMock()
    bridge.send.return_value = {"ok": True, "data": "receipt"}
    batch.register(bridge)
    await batch.batch([
        {"cmd": "set_vfx", "args": {"value": "999"}},
        {"cmd": "set_particle_property", "path": "/Particles", "prop": "amount", "value": "64"},
        {"cmd": "get_console_logs_since", "args": {"mark_id": "mark:1.5:example", "count": 1}},
    ])
    bridge.send.assert_awaited_once_with("batch", {"ops": [
        {"_public_rejection": "Unknown batch tool: set_vfx"},
        {"cmd": "set_vfx", "path": "/Particles", "prop": "amount", "value": "64"},
        {"cmd": "get_console_since", "args": {"since": 1.5, "count": 1}},
    ]})
    bridge.send.reset_mock()
    with pytest.raises(ToolError, match="Unknown batch tool: set_vfx"):
        await batch.batch_execute_atomic('["get_scene_tree","set_vfx"]')
    bridge.send.assert_not_awaited()
    await batch.batch_execute_atomic("get_scene_tree,get_console_logs")
    bridge.send.assert_awaited_once_with("batch_execute_atomic", {"ops": "get_scene_tree,get_console"})


def test_nested_batch_normalizes_rows_without_promoting_private_names():
    from godot_mcp.tools.batch import batch_payload

    children = [
        {"cmd": "get_particle_system", "args": {"path": "/Particles"}},
        {"cmd": "get_vfx", "args": {"path": "/Particles"}},
        {"cmd": "execute_batch", "ops": ["get_console_logs"]},
        {"ops": "get_vfx", "args": {"ops": '["get_console_logs"]'}, "cmd": "execute_batch_atomic"},
        {"cmd": "execute_batch_atomic", "args": {"ops": '["get_vfx"]'}},
        {"cmd": "execute_batch", "args": {"ops": "get_vfx"}},
    ]
    assert batch_payload([{"cmd": "execute_batch", "args": {"ops": children}}]) == {
        "ops": [{"cmd": "batch", "args": {"ops": [
            {"cmd": "get_vfx", "args": {"path": "/Particles"}},
            {"_public_rejection": "Unknown batch tool: get_vfx"},
            {"cmd": "batch", "ops": [{"cmd": "get_console", "count": 50}]},
            {"cmd": "batch_execute_atomic", "args": {"ops": "get_console"}},
            {"_public_rejection": "Unknown batch tool: get_vfx"},
            {"_public_rejection": "Argument ops of execute_batch must be of type list"},
        ]}}],
    }
    assert children[0]["cmd"] == "get_particle_system"

    assert list(batch_payload([{"args": {"depth": 1}, "cmd": "get_scene_tree"}])["ops"][0]) == ["cmd", "args"]

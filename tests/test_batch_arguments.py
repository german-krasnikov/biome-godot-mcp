"""An operation in a batch must reach the add-on exactly as the same direct call does, or not at all."""

from unittest.mock import AsyncMock

import pytest
from fastmcp.exceptions import ToolError

from godot_mcp.server import create_server
from godot_mcp.tools._generated_catalog import NATIVE_COMMANDS, TOOL_CATALOG
from godot_mcp.tools.batch import batch_payload

SAMPLES = {"str": "text", "int": 7, "float": 1.5, "bool": True, "dict": {"key": "value"}}
# A batch is not a single wire command, and a playtest file is read only by the direct call.
NOT_COMPARED = {"execute_batch", "execute_batch_atomic"}
SKIPPED_ARGUMENTS = {("run_playtest", "path"), ("sync_compilation", "timeout")}


def _row(name: str, args: dict) -> dict:
    return batch_payload([{"cmd": name, "args": args}])["ops"][0]


def _without_empty(args: dict) -> dict:
    """The add-on reads a missing text as an empty one."""
    return {key: value for key, value in args.items() if value != ""}


@pytest.mark.parametrize("only_required", [True, False])
@pytest.mark.parametrize("name", sorted(NATIVE_COMMANDS.keys() - NOT_COMPARED))
async def test_a_batch_row_sends_what_the_direct_call_sends(name, only_required):
    args = {
        argument["name"]: "mark:1.5:label" if argument["name"] == "mark_id" else SAMPLES[argument["type"]]
        for argument in TOOL_CATALOG[name]["args"]
        if (argument["required"] or not only_required) and (name, argument["name"]) not in SKIPPED_ARGUMENTS
    }
    if name == "run_playtest":
        args["script"] = "ASSERT"
    bridge = AsyncMock()
    bridge.send.return_value = {"ok": True, "data": "{}"}
    try:
        await create_server(bridge).call_tool(name, args)
    except (ToolError, ValueError):
        pass  # The reply is a stand-in. Only the request matters here.
    assert bridge.send.await_args_list, f"{name} sent nothing"
    command, direct = bridge.send.await_args_list[0].args

    row = _row(name, args)
    assert row.get("cmd") == command == NATIVE_COMMANDS[name], row
    if name != "sync_compilation":
        assert _without_empty(row["args"]) == _without_empty(direct)


@pytest.mark.parametrize(("op", "reason"), [
    ({"cmd": "set_node_property", "args": {"pth": "/A", "prop": "position", "value": "1,2"}}, "Unknown argument"),
    ({"cmd": "set_node_property", "pth": "/A", "prop": "position", "value": "1,2"}, "Unknown argument"),
    ({"cmd": "delete_node", "args": {}}, "Missing argument for delete_node: path"),
    ({"cmd": "delete_node", "args": {}, "path": "/A"}, "Missing argument for delete_node: path"),
    ("delete_node", "Missing argument for delete_node: path"),
    ({"cmd": "set_node_property", "args": {"path": "/A", "prop": "position", "value": 128}}, "must be of type str"),
    ({"cmd": "create_node", "args": {"node_type": "Node", "type": "Node", "parent": "", "name": "A"}}, "type"),
    ({"cmd": "get_scene_tree", "args": {"cmd": "delete_node"}}, "Unknown argument for get_scene_tree: cmd"),
    ({"cmd": "execute_batch_atomic", "args": {"ops": "delete_node"}}, "delete_node needs arguments"),
])
def test_a_wrong_row_never_reaches_the_editor(op, reason):
    row = batch_payload([op])["ops"][0]
    assert list(row) == ["_public_rejection"] and reason in row["_public_rejection"], row


def test_a_batch_still_takes_the_older_key_of_the_add_on():
    args = {"type": "Node2D", "parent": "", "name": "A"}
    assert _row("create_node", args) == _row("create_node", {"node_type": "Node2D", "parent": "", "name": "A"})
    assert args == {"type": "Node2D", "parent": "", "name": "A"}


async def test_an_atomic_batch_refuses_commands_that_need_arguments():
    bridge = AsyncMock()
    with pytest.raises(ToolError, match="delete_node needs arguments"):
        await create_server(bridge).call_tool("execute_batch_atomic", {"ops": "save_scene,delete_node"})
    bridge.send.assert_not_awaited()

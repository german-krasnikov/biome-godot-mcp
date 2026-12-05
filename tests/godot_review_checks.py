"""Public and independent native readbacks for the Godot review controls."""

import asyncio
import json
import sys

from biome_editor.reference_examples import check_reference_example, check_verification_example


async def check_reference_profiles(bridge, clients, fixture):
    original = fixture.read_bytes()

    async def verify_case(case):
        expected_details = (
            [] if fixture.exists() else ["broken: res://Reference.tscn -> res://Target.tres"]
        )
        observed = {}
        for tool in ("validate_references", "verify_after_change"):
            native = await bridge.send(tool, {})
            assert native["ok"], native
            report = json.loads(native["data"])
            for profile, client in clients.items():
                if profile == "compact":
                    result = await client.call_tool(
                        "read_game_tool", {"tool": tool, "output": "json"},
                    )
                else:
                    result = await client.call_tool(tool, {})
                assert not result.is_error
                public = result.structured_content or json.loads(result.content[0].text)
                assert public == report, (profile, tool, public, report)
                if tool == "verify_after_change":
                    check_verification_example(
                        case, public, compile_state="idle", require_missing_refs=True,
                    )
                    assert public["compile"]["errors"] == 0
                    refs = public["references"]
                else:
                    check_reference_example(case, public)
                    refs = public
                assert refs["details"] == expected_details
                assert refs["complete"] is True
                observed[profile, tool] = refs["missing_refs"]
        print(case, observed)

    await verify_case("live_target")
    try:
        fixture.unlink()
        await verify_case("deleted_target")
    finally:
        fixture.write_bytes(original)
    await verify_case("live_target")


async def check_nested_tree(client):
    tree = {"root_id": "/WideTree/Wide"}
    nested = {
        "cmd": "execute_batch", "ops": [
            {"cmd": "get_scene_tree", "args": {**tree, "format": "json"}},
        ],
    }
    result = await client.call_tool("edit_game_tool", {
        "tool": "execute_batch", "limit": 4, "args": {"ops": [nested]},
    })
    text = result.content[0].text
    start = text.index('{"')
    report, _ = json.JSONDecoder().raw_decode(text[start:])
    assert report["count"] == len(report["objects"]) == 4, text
    assert [row["name"] for row in report["objects"]] == [
        "Wide", "Sibling000", "Sibling001", "Sibling002",
    ]
    assert report["truncated"] and report["tree_limits"]["reasons"] == ["max_nodes"]
    print("nested tree native count", report["count"], report["tree_limits"]["reasons"])

    result = await client.call_tool("edit_game_tool", {
        "tool": "execute_batch", "limit": 4,
        "args": {"ops": [{"cmd": "get_scene_tree", "args": tree}]},
    })
    text = result.content[0].text
    report, _ = json.JSONDecoder().raw_decode(text[text.index('{"'):])
    assert report["format"] == "text" and report["count"] == 4
    assert report["tree_limits"]["reasons"] == ["max_nodes"]
    assert "Sibling002" in report["text"] and "Sibling003" not in report["text"]


async def check_nested_names(client, bridge, port):
    path = "/WideTree/Left/Particles"

    def set_amount(cmd, value):
        return {"cmd": cmd, "args": {"path": path, "prop": "amount", "value": str(value)}}

    async def amount():
        result = await bridge.send("get_node_properties", {"path": path})
        assert result["ok"], result
        return dict(line.split(": ", 1) for line in result["data"].splitlines() if ": " in line)["amount"]

    async def batch(ops):
        result = await client.call_tool("edit_game_tool", {"tool": "execute_batch", "args": {"ops": ops}})
        assert not result.is_error
        return result.content[0].text

    before = await amount()
    assert before == "32"
    try:
        text = await batch([
            {"cmd": "execute_batch", "args": {"ops": [
                set_amount("set_vfx", 999),
                {"cmd": "get_particle_system", "args": {"path": path}},
                set_amount("set_particle_property", 48),
            ]}},
            {"cmd": "execute_batch_atomic", "ops": "get_vfx", "args": {"ops": "get_scene_tree"}},
            {"cmd": "execute_batch_atomic", "args": {"ops": '["get_vfx"]'}},
        ])
        assert "[1] err:Unknown batch tool: set_vfx" in text
        assert "[2] ok:emitting:" in text and "amount: 32" in text
        assert "[3] ok:amount = 48" in text and await amount() == "48"
        assert "[2] ok:[1] ok:WideTree" in text
        assert "[3] err:Unknown batch tool: get_vfx" in text
    finally:
        await batch([set_amount("set_particle_property", before)])
        assert await amount() == before

    cli = await asyncio.create_subprocess_exec(
        sys.executable, "-c", "from godot_mcp.cli import main; main()",
        "call", "execute_batch", "--port", str(port), "--args", json.dumps({
            "ops": [{"cmd": "execute_batch", "args": {"ops": [
                {"cmd": "get_particle_system", "args": {"path": path}},
                {"cmd": "get_vfx", "args": {"path": path}},
            ]}}],
        }), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await cli.communicate()
    assert cli.returncode == 0, (stdout, stderr)
    assert "[1] ok:[1] ok:emitting:" in stdout.decode()
    assert "[2] err:Unknown batch tool: get_vfx" in stdout.decode()
    print("nested MCP/CLI names and native restored amount", before)

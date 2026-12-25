"""Run with GODOT_TEST_EDITOR pointing to a Godot .NET executable."""

import asyncio
import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from fastmcp.skills.client import SkillsClientExtension


@pytest.mark.skipif(not os.environ.get("GODOT_TEST_EDITOR"), reason="requires a Godot .NET editor")
async def test_reference_and_batch_contracts_in_editor(tmp_path, tmp_path_factory):
    from godot_mcp.bridge import GodotBridge
    from godot_review_checks import check_reference_profiles

    source = Path(__file__).resolve().parents[1] / "godot-plugin"
    shutil.copytree(source / "addons", tmp_path / "addons")
    project = tmp_path / "GodotPlugin.csproj"
    shutil.copyfile(source / project.name, project)

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    (tmp_path / "project.godot").write_text(f"""
config_version=5

[application]
config/name="Biome reference test"
config/features=PackedStringArray("C#", "GL Compatibility")

[biome_mcp]
port={port}

[dotnet]
project/assembly_name="GodotPlugin"

[editor_plugins]
enabled=PackedStringArray("res://addons/biome_mcp/plugin.cfg")

[rendering]
renderer/rendering_method="gl_compatibility"
""", encoding="utf-8")
    target = tmp_path / "Target.tres"
    target.write_text("""[gd_resource type="Gradient" format=3]

[resource]
""", encoding="utf-8")
    (tmp_path / "Reference.tscn").write_text("""[gd_scene load_steps=2 format=3]

[ext_resource type="Gradient" path="res://Target.tres" id="1"]

[node name="Reference" type="Node"]
metadata/target = ExtResource("1")
""", encoding="utf-8")

    wide = [
        '[gd_scene format=3]',
        '[node name="WideTree" type="Node"]',
        '[node name="Left" type="Node" parent="."]',
        '[node name="Twin" type="Node" parent="Left"]',
        '[node name="Right" type="Node" parent="."]',
        '[node name="Twin" type="Node" parent="Right"]',
        '[node name="Particles" type="GPUParticles3D" parent="Left"]\nemitting = false\namount = 32',
        '[node name="Particles" type="CPUParticles3D" parent="Right"]\nemitting = false\namount = 16',
        '[node name="Wide" type="Node" parent="."]',
        *[f'[node name="Sibling{i:03}" type="Node" parent="Wide"]' for i in range(120)],
    ]
    (tmp_path / "WideTree.tscn").write_text("\n\n".join(wide) + "\n", encoding="utf-8")

    (tmp_path / "Edits.tscn").write_text("""[gd_scene load_steps=4 format=3]

[sub_resource type="Environment" id="1"]

[sub_resource type="Animation" id="2"]
length = 1.0

[sub_resource type="AnimationLibrary" id="3"]
_data = {
"move": SubResource("2")
}

[node name="Edits" type="Node2D"]

[node name="World" type="WorldEnvironment" parent="."]
environment = SubResource("1")

[node name="Spawn" type="Marker2D" parent="."]
position = Vector2(1, 2)

[node name="Player" type="AnimationPlayer" parent="."]
libraries = {
"": SubResource("3")
}

[node name="Other" type="AnimationPlayer" parent="."]
""", encoding="utf-8")

    build = subprocess.run(
        ["dotnet", "build", str(project), "--nologo"],
        cwd=tmp_path, capture_output=True, text=True, timeout=120,
    )
    assert build.returncode == 0, build.stdout + build.stderr

    profile = tmp_path_factory.mktemp("godot-profile")
    editor_env = {
        **os.environ,
        "HOME": str(profile),
        "XDG_DATA_HOME": str(profile / "data"),
        "XDG_CONFIG_HOME": str(profile / "config"),
        "XDG_CACHE_HOME": str(profile / "cache"),
    }
    bridge = GodotBridge(port=port, expected_project_path=tmp_path)
    log = tmp_path / "editor.log"
    with log.open("w", encoding="utf-8") as output:
        editor = subprocess.Popen(
            [os.environ["GODOT_TEST_EDITOR"], "--headless", "--editor", "--path", str(tmp_path)],
            cwd=tmp_path, env=editor_env, stdout=output, stderr=subprocess.STDOUT,
        )
        try:
            for _ in range(150):
                if editor.poll() is not None:
                    pytest.fail(log.read_text(encoding="utf-8"))
                try:
                    _, writer = await asyncio.open_connection("127.0.0.1", port)
                except OSError:
                    await asyncio.sleep(0.2)
                else:
                    writer.close()
                    await writer.wait_closed()
                    break
            else:
                pytest.fail(log.read_text(encoding="utf-8"))
            await bridge.connect()

            for _ in range(150):
                assets = await bridge.send("list_assets", {"path": "res://", "ext": ".tscn"})
                if "res://Reference.tscn" in assets.get("data", ""):
                    break
                await asyncio.sleep(0.2)
            else:
                pytest.fail(f"{assets}\n{log.read_text(encoding='utf-8')}")

            opened = await bridge.send("open_scene", {"path": "res://Reference.tscn"})
            assert opened["ok"], opened

            async with (
                stdio_profile(port, "full") as full,
                stdio_profile(port, "compact") as compact,
            ):
                await check_reference_profiles(bridge, {"full": full, "compact": compact}, target)
            opened = await bridge.send("open_scene", {"path": "res://WideTree.tscn"})
            assert opened["ok"], opened
            await check_tree_profiles(bridge, port)
            opened = await bridge.send("open_scene", {"path": "res://Edits.tscn"})
            assert opened["ok"], opened
            from godot_live_checks import check_edits
            async with stdio_profile(port, "full") as full:
                await check_edits(full, bridge)
        finally:
            await bridge.close()
            if editor.poll() is None:
                editor.terminate()
                try:
                    editor.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    editor.kill()
                    editor.wait(timeout=5)


def stdio_profile(port: int, profile: str) -> Client:
    transport = StdioTransport(
        command=sys.executable,
        args=[
            "-c", "from godot_mcp.cli import main; main()",
            "serve", "--profile", profile,
        ],
        env={"GODOT_MCP_PORT": str(port)},
    )
    return Client(transport, extensions=[SkillsClientExtension()])


async def check_tree_profiles(bridge, port: int):
    from godot_mcp.skills import BATCH_SKILL

    async with stdio_profile(port, "full") as client:
        assert len(await client.list_tools()) == 127
        old = await client.call_tool("get_scene_tree", {"depth": 0})
        assert old.content[0].text == "WideTree [Node]"
        assert old.structured_content is None
        tree = await client.call_tool("get_scene_tree", {"format": "json", "depth": 2, "max_nodes": 8})
        snapshot = tree.structured_content
        assert isinstance(snapshot, dict), "Native tree JSON did not arrive as structuredContent"
        assert snapshot["count"] == len(snapshot["objects"]) == 8
        assert snapshot["truncated"] and snapshot["tree_limits"]["reasons"] == ["max_nodes"]
        summary = await client.call_tool("get_scene_tree", {"format": "summary", "depth": 0})
        assert summary.structured_content["count"] == 1
        assert summary.structured_content["tree_limits"]["reasons"] == ["depth"]
        assert summary.structured_content["tree_limits"]["resume_roots"] == [snapshot["objects"][0]["id"]]
        twins = [row for row in snapshot["objects"] if row["name"] == "Twin"]
        assert {row["path"] for row in twins} == {"/WideTree/Left/Twin", "/WideTree/Right/Twin"}
        assert len({row["id"] for row in twins}) == 2
        for row in twins:
            addressed = await client.call_tool("get_scene_tree", {"format": "json", "root_id": row["id"], "depth": 0})
            assert addressed.structured_content["objects"][0]["id"] == row["id"]

    async with stdio_profile(port, "compact") as client:
        assert {t.name for t in await client.list_tools()} == {
            "discover_tools", "tool_help", "read_game_tool", "edit_game_tool",
        }
        skill = await client.read_skill(f"skill://{BATCH_SKILL.name}/SKILL.md")
        assert BATCH_SKILL.instructions.strip() in skill.files["SKILL.md"].decode()
        bounded = await client.call_tool("read_game_tool", {
            "tool": "get_scene_tree", "args": {"root_id": "/WideTree/Wide"}, "limit": 4,
        })
        text = bounded.content[0].text
        assert "tree incomplete (max_nodes)" in text and "Sibling002" in text and "Sibling003" not in text
        projected = await client.call_tool("read_game_tool", {
            "tool": "get_scene_tree", "args": {"root_id": "/WideTree/Wide", "max_nodes": 3},
            "fields": ["objects"], "output": "json",
        })
        tree = json.loads(projected.content[0].text)
        assert [node["name"] for node in tree["objects"]] == ["Wide", "Sibling000", "Sibling001"]
        assert tree["truncated"] and tree["tree_limits"]["reasons"] == ["max_nodes"]
        paging = {"tool": "get_node_children", "output": "json", "fields": ["nodes"]}
        page = {"path": "/WideTree/Wide", "page_size": 5}
        read = await client.call_tool("read_game_tool", {**paging, "args": page})
        first = json.loads(read.content[0].text)
        cursor = first["next_cursor"]
        assert [node["name"] for node in first["nodes"]] == [f"Sibling{i:03}" for i in range(5)]
        read = await client.call_tool("read_game_tool", {**paging, "args": {**page, "cursor": cursor}})
        second = json.loads(read.content[0].text)
        assert [node["name"] for node in second["nodes"]] == [f"Sibling{i:03}" for i in range(5, 10)]

        victim = first["nodes"][2]
        rename = {"tool": "rename_node", "args": {"path": victim["id"], "new_name": "RenamedOnce"}}
        assert not (await client.call_tool("edit_game_tool", rename)).is_error
        try:
            actual = await bridge.send("get_scene_tree", {
                "format": "json", "root_id": victim["id"], "depth": 0,
            })
            assert json.loads(actual["data"])["objects"][0]["name"] == "RenamedOnce"
            stale = await client.call_tool("read_game_tool", {
                **paging, "args": {**page, "cursor": cursor},
            }, raise_on_error=False)
            assert stale.is_error and "Stale child cursor" in stale.content[0].text
        finally:
            rename["args"]["new_name"] = victim["name"]
            assert not (await client.call_tool("edit_game_tool", rename)).is_error
        restored = await bridge.send("get_scene_tree", {"format": "json", "root_id": victim["id"], "depth": 0})
        assert json.loads(restored["data"])["objects"][0] == {**victim, "depth": 0}

        from godot_review_checks import check_nested_names, check_nested_tree

        await check_nested_tree(client)
        await check_nested_names(client, bridge, port)
        for args, message in (
            ({"root_id": "/WideTree/Missing"}, "Node not found"),
            ({"max_nodes": 0}, "max_nodes must be"),
            ({"depth": "2"}, "valid integer"),
        ):
            error = await client.call_tool(
                "read_game_tool", {"tool": "get_scene_tree", "args": args}, raise_on_error=False,
            )
            assert error.is_error and message in error.content[0].text
        error = await client.call_tool("edit_game_tool", {
            "tool": "rename_node", "args": {"path": "/WideTree/Missing", "new_name": "Invalid"},
        }, raise_on_error=False)
        assert error.is_error and "Node not found" in error.content[0].text

        from godot_live_checks import check_particle_cutover

        await check_particle_cutover(client, bridge)

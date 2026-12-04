"""Run with GODOT_TEST_EDITOR pointing to a Godot .NET executable."""

import asyncio
import json
import os
import shutil
import socket
import subprocess
from pathlib import Path

import pytest
from biome_editor.reference_examples import check_reference_example
from fastmcp import Client


@pytest.mark.skipif(not os.environ.get("GODOT_TEST_EDITOR"), reason="requires a Godot .NET editor")
async def test_validate_references_in_editor(tmp_path, monkeypatch):
    from godot_mcp.bridge import GodotBridge
    from godot_mcp.server import mcp
    from godot_mcp.tools import verify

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

    build = subprocess.run(
        ["dotnet", "build", str(project), "--nologo"],
        cwd=tmp_path, capture_output=True, text=True, timeout=120,
    )
    assert build.returncode == 0, build.stdout + build.stderr

    profile = tmp_path / "profile"
    profile.mkdir()
    editor_env = {
        **os.environ,
        "HOME": str(profile),
        "XDG_DATA_HOME": str(profile / "data"),
        "XDG_CONFIG_HOME": str(profile / "config"),
        "XDG_CACHE_HOME": str(profile / "cache"),
    }
    bridge = GodotBridge(port=port, expected_project_path=tmp_path)
    monkeypatch.setattr(verify, "_bridge", bridge)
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

            async with Client(mcp) as client:
                live = await client.call_tool("validate_references", {})
                check_reference_example("live_target", live.content[0].text)

                target.unlink()
                deleted = await client.call_tool("validate_references", {})
                report = json.loads(deleted.content[0].text)
                check_reference_example("deleted_target", report)
                assert report["details"] == ["broken: res://Reference.tscn -> res://Target.tres"]
        finally:
            await bridge.close()
            if editor.poll() is None:
                editor.terminate()
                try:
                    editor.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    editor.kill()
                    editor.wait(timeout=5)

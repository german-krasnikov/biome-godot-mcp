"""Public edits in a live editor, each followed by an independent native readback."""


async def check_particle_cutover(client, bridge):
    left = "/WideTree/Left/Particles"
    right = "/WideTree/Right/Particles"

    async def native_values(path):
        result = await bridge.send("get_node_properties", {"path": path})
        assert result["ok"], result
        data = dict(line.split(": ", 1) for line in result["data"].splitlines() if ": " in line)
        return {key: data[key].lower() for key in ("amount", "lifetime", "emitting")}

    async def call(tool, args, *, write=False, error=None):
        result = await client.call_tool(
            "edit_game_tool" if write else "read_game_tool",
            {"tool": tool, "args": args},
            raise_on_error=error is None,
        )
        text = result.content[0].text
        if error is not None:
            assert result.is_error and error in text, text
        return text

    async def set_particle(prop, value, *, error=None):
        return await call(
            "set_particle_property", {"path": left, "prop": prop, "value": value}, write=True, error=error,
        )

    left_before = await native_values(left)
    right_before = await native_values(right)
    assert left_before["amount"] == "32" and right_before["amount"] == "16"
    assert left_before["emitting"] == right_before["emitting"] == "false"
    try:
        assert "amount: 32" in await call("get_particle_system", {"path": left})
        for tool, write in (("get_particle_system", False), ("play_particles", True), ("restart_particles", True)):
            await call(tool, {"path": "/WideTree/Left/Twin"}, write=write, error="not a GPU or CPU particle system")
        await set_particle("amount", "64")
        await set_particle("lifetime", "2.5")
        observed = await native_values(left)
        assert observed == {"amount": "64", "lifetime": "2.5", "emitting": "false"}
        await set_particle("amount", "not-a-number", error="Invalid Int")
        await set_particle("lifetime", "NaN", error="Invalid Float")
        await set_particle("emitting", "maybe", error="Invalid Bool")
        await set_particle("missing_property", "1", error="Unknown particle property")
        assert await native_values(left) == observed

        await call("play_particles", {"path": left}, write=True)
        assert (await native_values(left))["emitting"] == "true"
        await call("stop_particles", {"path": left}, write=True)
        assert (await native_values(left))["emitting"] == "false"
        assert "restarted" in await call("restart_particles", {"path": left}, write=True)
        assert (await native_values(left))["emitting"] == "true"
        await call("stop_particles", {"path": left}, write=True)

        normal = await call("execute_batch", {"ops": [
            {"cmd": "set_vfx", "args": {"path": right, "prop": "amount", "value": "999"}},
            {"cmd": "set_particle_property", "args": {"path": left, "prop": "amount", "value": "48"}},
            {"cmd": "get_particle_system", "args": {"path": left}},
        ]}, write=True)
        assert "[1] err:Unknown batch tool: set_vfx" in normal
        assert "[2] ok:amount = 48" in normal and "[3] ok:" in normal and "amount: 48" in normal
        assert (await native_values(left))["amount"] == "48"
        await call("execute_batch_atomic", {"ops": '["undo","set_vfx"]'}, write=True, error="Unknown batch tool")
        assert (await native_values(left))["amount"] == "48"
        assert "[1] ok:WideTree" in await call("execute_batch_atomic", {"ops": "get_scene_tree"}, write=True)
        assert await native_values(right) == right_before
    finally:
        await set_particle("amount", left_before["amount"])
        await set_particle("lifetime", left_before["lifetime"])
        await call("stop_particles", {"path": left}, write=True)
        assert await native_values(left) == left_before
        assert await native_values(right) == right_before


async def check_edits(client, bridge):
    """An edit does what it reports. A wrong value, name or key is an error and changes nothing."""
    async def native(cmd, **args):
        result = await bridge.send(cmd, args)
        assert result["ok"], result
        return result["data"]

    async def values(path):
        lines = (await native("get_node_properties", path=path)).splitlines()
        return dict(line.split(": ", 1) for line in lines if ": " in line)

    async def call(tool, error=None, **args):
        result = await client.call_tool(tool, args, raise_on_error=False)
        text = result.content[0].text
        assert result.is_error == (error is not None) and (error or "") in text, (tool, args, text)
        return text

    async def refused(tool, error, node="Spawn", **args):
        before = await values(node), await native("get_scene_tree", depth=5)
        await call(tool, error, **args)
        assert (await values(node), await native("get_scene_tree", depth=5)) == before, (tool, args)

    # Values are converted to the type of the property.
    for prop, value, expected in (
        ("position", "128,64", "(128, 64)"), ("position", "(5, 6.5)", "(5, 6.5)"), ("visible", "no", "false"),
        ("visible", "true", "true"), ("z_index", "3", "3"), ("modulate", "1,0,0", "(1, 0, 0, 1)"),
        ("modulate", "#00ff00", "(0, 1, 0, 1)"), ("modulate", "red", "(1, 0, 0, 1)"), ("rotation", "0.1", "0.1"),
        # The same value again is not a refusal, even if Godot stores 33.3 as 33.29999.
        ("rotation", "0.1", "0.1"), ("rotation_degrees", "33.3", "33."), ("rotation_degrees", "33.3", "33."),
        ("material", "CanvasItemMaterial", "CanvasItemMaterial"), ("metadata/tag", "blue", "blue"),
    ):
        reply = await call("set_node_property", path="Spawn", prop=prop, value=value)
        assert expected in reply, (prop, reply)
        assert expected in (await values("Spawn")).get(prop, expected), (prop, reply)
    for prop, value, error in (
        ("position", "abc", "Invalid Vector2"), ("position", "1,2,3", "Invalid Vector2"), ("visible", "maybe", "Invalid Bool"),
        ("z_index", "1.5", "Expected a whole number"), ("transform", "1,2", "cannot be set from text"), ("material", "res://missing.tres", "Cannot load"), ("positon", "1,2", "no property"),
        ("z_index", "99999", "did not change"), ("material", "Gradient", "did not change"),
        ("modulate", "reddish", "such as red"), ("modulate", "100", "such as red"),
        ("metadata/my tag", "x", "did not change"),
    ):
        await refused("set_node_property", error, path="Spawn", prop=prop, value=value)
    await call("set_transform", path="Spawn", position="10,20", rotation="90", scale="2,3")
    moved = await values("Spawn")
    assert (moved["position"], moved["scale"], moved["rotation"][:6]) == ("(10, 20)", "(2, 3)", "1.5707"), moved
    await refused("set_transform", "Invalid Vector2", path="Spawn", position="99,99", scale="abc")

    # Commands whose wrapper could not reach their module
    assert len(await call("fingerprint")) == 40
    for param, value, expected in (
        ("fog_enabled", "true", "true"), ("fog_enabled", "false", "false"), ("background_color", "1,0,0", "(1, 0, 0, 1)"),
        ("ambient_light_energy", "0.5", "0.5"),
    ):
        await call("environment", path="World", action="set", param=param, value=value)
        assert f"{param}: {expected}" in (await call("environment", path="World")).splitlines()
    await refused("environment", "Invalid Bool", path="World", action="set", param="fog_enabled", value="maybe")
    await refused("environment", "no property", path="World", action="set", param="fog", value="true")
    clip = {"path": "Player", "animation": "move"}
    await call("add_track", **clip, type="value", target="Spawn:position")
    await call("add_track", "Unknown track type", **clip, type="sideways", target="Spawn:position")
    assert await call("list_tracks", **clip) == "track 0: type=Value path=Spawn:position"
    await call("set_keyframe", **clip, track=0, time=0.0, value="1,2")
    await call("set_keyframe", **clip, track=0, time=1.0, value="101,52")
    await call("set_keyframe", "Invalid Vector2", **clip, track=0, time=0.5, value="abc")
    await call("set_keyframe", "No track 7", **clip, track=7, time=0.5, value="1,2")
    for track, (kind, target, value, error, key) in enumerate((
        ("bezier", "Spawn:position:x", "42.5", None, "42.5"),
        ("bezier", "Spawn:position", "5,6", "takes one number", None),
        ("value", "Spawn:modulate:rr", "1", "no property", None),
        ("value", "Spawn:material:blend_mode", "1", None, "1"),
        ("value", "Spawn:material:blend_mod", "1", "no property", None),
        # Not "Player": an animation that starts itself freezes Godot.
        ("animation", "Other", "idle", None, "idle"),
        ("audio", "Player", "res://a.ogg", "Only value, bezier and animation", None),
    ), start=1):
        assert await call("add_track", **clip, type=kind, target=target) == f"track: {track}"
        await call("set_keyframe", error, **clip, track=track, time=0.0, value=value)
        assert (key or "(no keys)") in await call("get_keyframes", **clip, track=track)
    assert await call("get_keyframes", **clip, track=0) == "t=0: (1, 2)\nt=1: (101, 52)"
    await call("play_timeline", "Animation not found", path="Player", animation="missing")
    await call("play_timeline", **clip, from_time=0.5)
    await call("stop_timeline", path="Player")

    # A batch checks each row like a direct call. A wrong key must not reach the scene root.
    root = await values("Edits")
    rows = await call("execute_batch", ops=[
        {"cmd": "set_node_property", "args": {"pth": "Spawn", "prop": "position", "value": "9,9"}},
        {"cmd": "delete_node", "args": {"pth": "Spawn"}},
        {"cmd": "set_node_property", "args": {"path": "Spawn", "prop": "position", "value": 128}},
        {"cmd": "set_node_property", "args": {"path": "Spawn", "prop": "position", "value": "7,8"}},
        {"cmd": "create_node", "args": {"node_type": "Node2D", "parent": "", "name": "FromBatch"}},
        {"cmd": "environment", "args": {"path": "World"}},
    ])
    status = [line.partition("] ")[2].partition(":")[0] for line in rows.splitlines() if line.startswith("[")]
    assert status == ["err", "err", "err", "ok", "ok", "ok"], rows
    assert await values("Edits") == root and (await values("Spawn"))["position"] == "(7, 8)"
    assert "FromBatch [Node2D]" in await native("get_scene_tree", depth=1)
    await refused("execute_batch_atomic", "delete_node needs arguments", ops="get_scene_tree,delete_node")
    for path in ("", "Edits", "/Edits"):
        await refused("delete_node", "scene root cannot be deleted", path=path)

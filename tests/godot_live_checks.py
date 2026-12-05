"""Independent native readback for the particle naming cutover."""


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

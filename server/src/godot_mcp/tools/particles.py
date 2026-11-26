"""Godot GPUParticles tools — get params, set param, restart, stop."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def particle_system(path: str, action: str = "get", param: str = "", value: str = "") -> str:
    """Control a GPUParticles2D/3D node: get params, set a param, restart, or stop."""
    result = await _bridge.send("particle_system", {
        "path": path,
        "action": action,
        "param": param,
        "value": value,
    })
    return result.get("data", "")
